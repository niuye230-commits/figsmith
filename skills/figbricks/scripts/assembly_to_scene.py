#!/usr/bin/env python3
"""Bridge FigBricks `assembly.json` to FigSmith `scene.json` (v1) for native PPTX / Figma handoff.

Native-First Mode (default):
- `rect_block` (card/pill without corner badge) -> native editable `rect` + `text` (with `runs` for math & `angle` for vertical)
- `data_slot` with real `imagePath` -> native `assets` + `image` node (+ optional border `rect`)
- `groups` -> native editable `rect` + `text`
- `annotations` (plain or `math: true`) -> native editable `text` (with `runs` for sub/superscripts)
- Complex geometric atoms (`cuboid_3d`, `trapezoid_block`, `matrix_grid`, `icon_*`, `op_*`, etc.) -> crisp vector `svg` nodes (OpenXML `a:svgBlip` in PPTX / native vector groups in Figma)
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from assemble_figure import MATH_TOKEN_RE, _render_rich_annotation, compile_assembly
from common import HEX_RE, lighten, resolve_library_layers

PLAIN_HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
DRAWABLE_SVG_TAGS = {"path", "rect", "circle", "ellipse", "line", "polyline", "polygon"}
FORBIDDEN_SVG_TAGS = {"text", "tspan", "image", "use", "script", "style", "foreignObject"}
ET.register_namespace("", "http://www.w3.org/2000/svg")


def _safe_hex(color: str | None, fallback: str = "#1E293B", *, allow_none: bool = False) -> str:
    if color is None:
        return fallback
    c = str(color).strip()
    if allow_none and c.lower() == "none":
        return "none"
    if PLAIN_HEX_RE.match(c):
        return c
    return fallback


def _parse_math_runs(expr: str, size: float) -> tuple[str, list[dict[str, Any]]]:
    """Convert `x_s`, `M_{obj}`, `k_s^T`, `)^ρ` into plain text + FigSmith scene.v1 `runs`."""
    plain_parts: list[str] = []
    runs: list[dict[str, Any]] = []
    pos = 0
    cursor = 0
    sub_sz = max(7.0, round(size * 0.72, 1))

    for m in MATH_TOKEN_RE.finditer(expr):
        if m.start() > pos:
            chunk = expr[pos : m.start()]
            plain_parts.append(chunk)
            cursor += len(chunk)
        op = m.group(1)
        body = m.group(2)
        if body.startswith("{") and body.endswith("}"):
            body = body[1:-1]
        if body:
            plain_parts.append(body)
            runs.append(
                {
                    "start": cursor,
                    "length": len(body),
                    "baseline": -0.25 if op == "_" else 0.35,
                    "size": sub_sz,
                }
            )
            cursor += len(body)
        pos = m.end()

    if pos < len(expr):
        plain_parts.append(expr[pos:])
    return "".join(plain_parts), runs


def _primary_font_family(theme: dict[str, str]) -> str:
    raw = str(theme.get("font_family", "Arial"))
    first = raw.split(",")[0].strip().strip("\"'")
    return first or "Arial"


def _local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[1] if "}" in tag else tag


def _parse_px_or_em(raw: str | None, base_size: float) -> float:
    if not raw:
        return 0.0
    s = raw.strip().lower()
    try:
        if s.endswith("em"):
            return float(s[:-2]) * base_size
        if s.endswith("px"):
            return float(s[:-2])
        return float(s)
    except ValueError:
        return 0.0


def _extract_svg_text_runs(text_el: ET.Element, base_size: float, scale: float) -> tuple[str, list[dict[str, Any]]]:
    """Extract plain string + FigSmith `runs` from an SVG `<text>` element with optional `<tspan>` math scripts."""
    plain_parts: list[str] = []
    runs: list[dict[str, Any]] = []
    cursor = 0

    if text_el.text:
        plain_parts.append(text_el.text)
        cursor += len(text_el.text)

    cur_baseline = 0.0
    for child in text_el:
        if _local_tag(child.tag) == "tspan":
            dy = _parse_px_or_em(child.attrib.get("dy"), base_size)
            child_sz_raw = _parse_px_or_em(child.attrib.get("font-size"), base_size)
            if abs(dy) > 0.4:
                if cur_baseline == 0.0:
                    cur_baseline = -0.25 if dy > 0 else 0.35
                elif (cur_baseline < 0 and dy < 0) or (cur_baseline > 0 and dy > 0):
                    cur_baseline = 0.0
            elif child_sz_raw > 0 and child_sz_raw >= base_size * 0.92:
                cur_baseline = 0.0

            chunk = "".join(child.itertext())
            if chunk:
                plain_parts.append(chunk)
                if cur_baseline != 0.0:
                    eff_sz = (child_sz_raw * scale) if child_sz_raw > 0 else (base_size * scale * 0.72)
                    runs.append(
                        {
                            "start": cursor,
                            "length": len(chunk),
                            "baseline": cur_baseline,
                            "size": max(7.0, round(eff_sz, 1)),
                        }
                    )
                cursor += len(chunk)
        if child.tail:
            cur_baseline = 0.0
            plain_parts.append(child.tail)
            cursor += len(child.tail)

    return "".join(plain_parts), runs


def _split_svg_text_nodes(
    svg_str: str,
    *,
    box_x: float,
    box_y: float,
    box_w: float,
    box_h: float,
    id_prefix: str,
    family: str,
) -> tuple[str | None, list[dict[str, Any]]]:
    """Strip `<text>` (and forbidden tags) from inline SVG and emit them as native editable FigSmith `text` nodes.

    Guarantees 100% compliance with FigSmith's strict `validate_scene.py` (`SVG_FORBIDDEN_TAG`)
    while making EVERY label inside trapezoids, loss badges, heatmaps, and math blocks natively editable in PPTX & Figma!
    """
    try:
        root = ET.fromstring(svg_str)
    except ET.ParseError:
        return svg_str, []

    vb = root.attrib.get("viewBox", "")
    vb_nums = [float(v) for v in re.findall(r"[-+]?\d*\.?\d+", vb)]
    if len(vb_nums) == 4 and vb_nums[2] > 0 and vb_nums[3] > 0:
        vx, vy, vw, vh = vb_nums
    else:
        vx, vy, vw, vh = 0.0, 0.0, max(1.0, box_w), max(1.0, box_h)

    sx = box_w / vw
    sy = box_h / vh
    scale = (sx + sy) / 2.0
    extracted: list[dict[str, Any]] = []
    txt_counter = 0

    def _walk(parent: ET.Element, tx: float, ty: float) -> None:
        nonlocal txt_counter
        to_remove: list[ET.Element] = []
        for child in list(parent):
            tag = _local_tag(child.tag)
            if tag == "text":
                raw_x = float(child.attrib.get("x", "0") or 0.0) + tx
                raw_y = float(child.attrib.get("y", "0") or 0.0) + ty
                raw_sz = _parse_px_or_em(child.attrib.get("font-size"), 12.0) or 12.0
                plain, runs = _extract_svg_text_runs(child, raw_sz, scale)
                if plain.strip():
                    txt_counter += 1
                    sz = max(7.0, round(raw_sz * scale, 1))
                    cx = box_x + (raw_x - vx) * sx
                    cy = box_y + (raw_y - vy) * sy
                    anchor = str(child.attrib.get("text-anchor", "middle")).lower()
                    align = "left" if anchor == "start" else ("right" if anchor == "end" else "center")
                    fw_raw = str(child.attrib.get("font-weight", "400")).lower()
                    bold = fw_raw in ("bold", "600", "700", "800", "900")
                    italic = str(child.attrib.get("font-style", "")).lower() == "italic"
                    weight = "Bold Italic" if (bold and italic) else ("Bold" if bold else ("Italic" if italic else "Regular"))
                    color = _safe_hex(child.attrib.get("fill"), "#0F172A")

                    est_w = max(24.0, len(plain) * sz * (0.76 if bold else 0.70) + 14.0)
                    est_h = max(16.0, sz * 1.55)
                    x0 = cx if align == "left" else (cx - est_w if align == "right" else cx - est_w / 2.0)
                    y0 = cy - est_h / 2.0

                    tnode: dict[str, Any] = {
                        "id": f"{id_prefix}_txt_{txt_counter}",
                        "name": f"Label: {plain}",
                        "type": "text",
                        "x": round(x0, 2),
                        "y": round(y0, 2),
                        "w": round(est_w, 2),
                        "h": round(est_h, 2),
                        "text": plain,
                        "size": sz,
                        "family": family,
                        "weight": weight,
                        "color": color,
                        "align": align,
                        "valign": "middle",
                    }
                    if runs:
                        tnode["runs"] = runs

                    tf = child.attrib.get("transform", "")
                    m_rot = re.search(r"rotate\(\s*([-+]?\d*\.?\d+)(?:[\s,]+([-+]?\d*\.?\d+)[\s,]+([-+]?\d*\.?\d+))?\s*\)", tf)
                    if m_rot:
                        ang = float(m_rot.group(1))
                        if abs(ang) > 0.01:
                            tnode["angle"] = ang
                            if m_rot.group(2) is not None and m_rot.group(3) is not None:
                                rcx = box_x + (float(m_rot.group(2)) + tx - vx) * sx
                                rcy = box_y + (float(m_rot.group(3)) + ty - vy) * sy
                                tnode["center"] = [round(rcx, 2), round(rcy, 2)]
                            else:
                                tnode["center"] = [round(cx, 2), round(cy, 2)]
                    extracted.append(tnode)
                to_remove.append(child)
            elif tag in FORBIDDEN_SVG_TAGS:
                to_remove.append(child)
            else:
                dx, dy = 0.0, 0.0
                tf = child.attrib.get("transform", "")
                m_tr = re.search(r"translate\(\s*([-+]?\d*\.?\d+)(?:[\s,]+([-+]?\d*\.?\d+))?\s*\)", tf)
                if m_tr:
                    dx = float(m_tr.group(1))
                    dy = float(m_tr.group(2)) if m_tr.group(2) is not None else 0.0
                _walk(child, tx + dx, ty + dy)

        for rem in to_remove:
            parent.remove(rem)

    _walk(root, 0.0, 0.0)
    has_drawable = any(_local_tag(el.tag) in DRAWABLE_SVG_TAGS for el in root.iter())
    cleaned_svg = ET.tostring(root, encoding="unicode") if has_drawable else None
    return cleaned_svg, extracted


def _path_endpoints(d: str) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float], tuple[float, float]] | None:
    """Extract (start_pt, start_dir, end_pt, end_dir) from an absolute SVG path `d`."""
    tokens = re.findall(r"[MLQCHV]|[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", d)
    if not tokens:
        return None
    i = 0
    cmd = ""
    cur = (0.0, 0.0)
    start_pt: tuple[float, float] | None = None
    start_dir: tuple[float, float] | None = None
    end_pt: tuple[float, float] | None = None
    end_dir: tuple[float, float] | None = None

    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
            continue
        if cmd == "M" and i + 1 < len(tokens):
            cur = (float(tokens[i]), float(tokens[i + 1]))
            if start_pt is None:
                start_pt = cur
            end_pt = cur
            i += 2
            cmd = "L"
        elif cmd == "L" and i + 1 < len(tokens):
            nxt = (float(tokens[i]), float(tokens[i + 1]))
            vec = (nxt[0] - cur[0], nxt[1] - cur[1])
            if math.hypot(*vec) > 1e-4:
                if start_dir is None:
                    start_dir = vec
                end_dir = vec
            cur = nxt
            end_pt = cur
            i += 2
        elif cmd == "Q" and i + 3 < len(tokens):
            cp = (float(tokens[i]), float(tokens[i + 1]))
            nxt = (float(tokens[i + 2]), float(tokens[i + 3]))
            v0 = (cp[0] - cur[0], cp[1] - cur[1])
            v1 = (nxt[0] - cp[0], nxt[1] - cp[1])
            if math.hypot(*v0) < 1e-4:
                v0 = (nxt[0] - cur[0], nxt[1] - cur[1])
            if math.hypot(*v1) < 1e-4:
                v1 = (nxt[0] - cur[0], nxt[1] - cur[1])
            if start_dir is None and math.hypot(*v0) > 1e-4:
                start_dir = v0
            if math.hypot(*v1) > 1e-4:
                end_dir = v1
            cur = nxt
            end_pt = cur
            i += 4
        elif cmd == "C" and i + 5 < len(tokens):
            c1 = (float(tokens[i]), float(tokens[i + 1]))
            c2 = (float(tokens[i + 2]), float(tokens[i + 3]))
            nxt = (float(tokens[i + 4]), float(tokens[i + 5]))
            v0 = (c1[0] - cur[0], c1[1] - cur[1])
            v1 = (nxt[0] - c2[0], nxt[1] - c2[1])
            if math.hypot(*v0) < 1e-4:
                v0 = (nxt[0] - cur[0], nxt[1] - cur[1])
            if math.hypot(*v1) < 1e-4:
                v1 = (nxt[0] - cur[0], nxt[1] - cur[1])
            if start_dir is None and math.hypot(*v0) > 1e-4:
                start_dir = v0
            if math.hypot(*v1) > 1e-4:
                end_dir = v1
            cur = nxt
            end_pt = cur
            i += 6
        elif cmd == "H" and i < len(tokens):
            nxt = (float(tokens[i]), cur[1])
            vec = (nxt[0] - cur[0], 0.0)
            if math.hypot(*vec) > 1e-4:
                if start_dir is None:
                    start_dir = vec
                end_dir = vec
            cur = nxt
            end_pt = cur
            i += 1
        elif cmd == "V" and i < len(tokens):
            nxt = (cur[0], float(tokens[i]))
            vec = (0.0, nxt[1] - cur[1])
            if math.hypot(*vec) > 1e-4:
                if start_dir is None:
                    start_dir = vec
                end_dir = vec
            cur = nxt
            end_pt = cur
            i += 1
        else:
            i += 1

    if start_pt and start_dir and end_pt and end_dir:
        return start_pt, start_dir, end_pt, end_dir
    return None


def _arrowhead_polygon(tip: tuple[float, float], direction: tuple[float, float], stroke_width: float, color: str) -> str:
    """Emit a pure `<polygon>` chevron arrowhead (avoids `<marker>` portability issues in PPTX/Figma)."""
    mag = math.hypot(direction[0], direction[1])
    if mag < 1e-4:
        return ""
    ux, uy = direction[0] / mag, direction[1] / mag
    px, py = -uy, ux
    length = max(7.0, stroke_width * 4.6)
    half_w = length * 0.44
    notch = length * 0.72
    tx, ty = tip
    p_left = (tx - length * ux + half_w * px, ty - length * uy + half_w * py)
    p_notch = (tx - notch * ux, ty - notch * uy)
    p_right = (tx - length * ux - half_w * px, ty - length * uy - half_w * py)
    pts = f"{tx:.2f},{ty:.2f} {p_left[0]:.2f},{p_left[1]:.2f} {p_notch[0]:.2f},{p_notch[1]:.2f} {p_right[0]:.2f},{p_right[1]:.2f}"
    return f'  <polygon points="{pts}" fill="{color}"/>'


def _emit_native_rect_block(
    b: dict[str, Any],
    *,
    family: str,
    nodes: list[dict[str, Any]],
) -> bool:
    """Emit a `rect_block` as native FigSmith `rect` + `text` nodes. Returns False to fall back to SVG."""
    params = b.get("params") or {}
    theme = b.get("theme") or {}
    variant = str(params.get("variant", "card")).lower()
    if variant not in ("card", "pill") or params.get("badge"):
        return False

    bx, by, bw, bh = float(b["x"]), float(b["y"]), float(b["w"]), float(b["h"])
    pad = 1.5
    rw, rh = max(2.0, bw - 2 * pad), max(2.0, bh - 2 * pad)
    r = float(params.get("radius", rh / 2.0 if variant == "pill" else 8.0))
    fill = _safe_hex(params.get("fill") or theme.get("primary_light"), "#EBF4FF", allow_none=True)
    stroke = _safe_hex(params.get("stroke") or theme.get("primary"), "#2B6CB0", allow_none=True)
    sw = float(params.get("stroke_width", 1.6))

    nodes.append(
        {
            "id": f"rect_{b['id']}",
            "name": f"Box: {b['id']}",
            "type": "rect",
            "x": round(bx + pad, 2),
            "y": round(by + pad, 2),
            "w": round(rw, 2),
            "h": round(rh, 2),
            "fill": fill,
            "stroke": stroke,
            "r": round(min(r, min(rw, rh) / 2.0), 2),
            "sw": round(sw, 2),
        }
    )

    title = str(params.get("title", ""))
    subtitle = str(params.get("subtitle", ""))
    if not title and not subtitle:
        return True

    font_size = float(params.get("font_size", 13.0))
    italic = bool(params.get("italic", False))
    bold = bool(params.get("bold", True))
    math_sub = bool(params.get("math", False))
    orientation = str(params.get("orientation", "horizontal")).lower()
    is_vert = orientation in ("vertical", "vertical_down", "vertical_up")
    text_color = _safe_hex(theme.get("text"), "#0F172A")
    weight = "Bold Italic" if (bold and italic) else ("Bold" if bold else ("Italic" if italic else "Regular"))

    if is_vert and title:
        angle = -90.0 if orientation == "vertical_up" else 90.0
        plain_t, runs = _parse_math_runs(title, font_size) if math_sub else (title, [])
        cx, cy = bx + bw / 2.0, by + bh / 2.0
        # For rotated textbox, width spans vertical height of the box
        tb_w = max(24.0, bh - 4.0)
        tb_h = max(18.0, bw - 2.0)
        tnode: dict[str, Any] = {
            "id": f"text_{b['id']}",
            "name": f"Label: {plain_t}",
            "type": "text",
            "x": round(cx - tb_w / 2.0, 2),
            "y": round(cy - tb_h / 2.0, 2),
            "w": round(tb_w, 2),
            "h": round(tb_h, 2),
            "text": plain_t,
            "size": font_size,
            "family": family,
            "weight": weight,
            "color": text_color,
            "align": "center",
            "valign": "middle",
            "angle": angle,
            "center": [round(cx, 2), round(cy, 2)],
        }
        if runs:
            tnode["runs"] = runs
        nodes.append(tnode)
        return True

    if subtitle:
        sub_bold = bool(params.get("subtitle_bold", False))
        sub_color = _safe_hex(
            params.get("subtitle_color") or (theme.get("text") if sub_bold else theme.get("muted")),
            "#475569",
        )
        sub_weight = "Bold" if sub_bold else "Regular"
        sub_size = font_size if sub_bold else max(9.5, font_size - 2.5)
        plain_t, runs = _parse_math_runs(title, font_size) if math_sub else (title, [])
        t1: dict[str, Any] = {
            "id": f"text_{b['id']}_title",
            "name": f"Title: {plain_t}",
            "type": "text",
            "x": round(bx + 2.0, 2),
            "y": round(by + bh * 0.14, 2),
            "w": round(max(12.0, bw - 4.0), 2),
            "h": round(max(12.0, bh * 0.42), 2),
            "text": plain_t,
            "size": font_size,
            "family": family,
            "weight": weight,
            "color": text_color,
            "align": "center",
            "valign": "middle",
        }
        if runs:
            t1["runs"] = runs
        nodes.append(t1)
        nodes.append(
            {
                "id": f"text_{b['id']}_sub",
                "name": f"Subtitle: {subtitle}",
                "type": "text",
                "x": round(bx + 2.0, 2),
                "y": round(by + bh * 0.50, 2),
                "w": round(max(12.0, bw - 4.0), 2),
                "h": round(max(12.0, bh * 0.40), 2),
                "text": subtitle,
                "size": sub_size,
                "family": family,
                "weight": sub_weight,
                "color": sub_color,
                "align": "center",
                "valign": "middle",
            }
        )
    elif title:
        plain_t, runs = _parse_math_runs(title, font_size) if math_sub else (title, [])
        tnode = {
            "id": f"text_{b['id']}",
            "name": f"Label: {plain_t}",
            "type": "text",
            "x": round(bx + 2.0, 2),
            "y": round(by + 2.0, 2),
            "w": round(max(12.0, bw - 4.0), 2),
            "h": round(max(12.0, bh - 4.0), 2),
            "text": plain_t,
            "size": font_size,
            "family": family,
            "weight": weight,
            "color": text_color,
            "align": "center",
            "valign": "middle",
        }
        if runs:
            tnode["runs"] = runs
        nodes.append(tnode)
    return True


def assembly_to_scene_v1(
    spec: dict[str, Any],
    *,
    library_dir: Path,
    user_library_dir: Path | None = None,
    base_dir: Path | None = None,
    out_scene_dir: Path | None = None,
    native_primitives: bool = True,
    target_width: float | None = None,
) -> dict[str, Any]:
    """Convert an assembly.json spec into a schema-valid FigSmith scene.json v1."""
    _, report = compile_assembly(
        spec,
        library_dir=library_dir,
        user_library_dir=user_library_dir,
        base_dir=base_dir,
        show_ports=False,
    )
    cw = report["canvas"]["w"]
    ch = report["canvas"]["h"]
    bg = report["canvas"]["background"]
    base_theme = report["theme"]
    family = _primary_font_family(base_theme)
    palettes = spec.get("palettes") or {}
    nodes: list[dict[str, Any]] = []
    assets: dict[str, dict[str, Any]] = {}

    # 1. Groups -> native editable rect + text nodes
    for idx, g in enumerate(report["groups"], start=1):
        gid = g.get("id", f"group_{idx}")
        gx, gy, gw, gh = float(g["x"]), float(g["y"]), float(g["w"]), float(g["h"])
        g_theme = dict(base_theme)
        if g.get("palette") and g["palette"] in palettes:
            g_theme.update(palettes[g["palette"]])
        raw_fill = g.get("fill") or lighten(g_theme["primary_light"], 0.35)
        g_fill = _safe_hex(raw_fill, "#F8FAFC", allow_none=True)
        g_stroke = _safe_hex(g.get("stroke") or g_theme["primary"], "#334155", allow_none=True)
        rect_node: dict[str, Any] = {
            "id": f"group_box_{gid}",
            "name": g.get("label") or f"Group {gid}",
            "type": "rect",
            "x": gx,
            "y": gy,
            "w": gw,
            "h": gh,
            "fill": g_fill,
            "stroke": g_stroke,
            "r": float(g.get("r", 12.0)),
            "sw": 1.5,
            "opacity": 0.72 if g_fill != "none" else 1.0,
        }
        if g.get("dashed", True):
            rect_node["dash"] = "6 4"
        nodes.append(rect_node)

        if g.get("label"):
            pos = g.get("labelPosition", "top-left")
            align = "center" if pos in ("top-center", "bottom-center") else "left"
            ty = (gy + gh - 22.0) if pos == "bottom-center" else (gy + 4.0)
            tx = gx + 10.0
            nodes.append(
                {
                    "id": f"group_label_{gid}",
                    "name": f"Label: {g['label']}",
                    "type": "text",
                    "x": tx,
                    "y": ty,
                    "w": max(40.0, gw - 20.0),
                    "h": 20.0,
                    "text": str(g["label"]),
                    "size": 12.0,
                    "family": family,
                    "weight": "Bold",
                    "color": _safe_hex(g_stroke, "#1E293B"),
                    "align": align,
                    "valign": "middle",
                }
            )

    # 2. Bricks -> Native-First (`rect`+`text` for rect_block, `image` for real data_slot, `svg` for complex geometry)
    for b in report["bricks"]:
        emitted_native = False
        if native_primitives and b["brick"] == "rect_block":
            emitted_native = _emit_native_rect_block(b, family=family, nodes=nodes)
        elif native_primitives and b["brick"] == "data_slot":
            params = b.get("params") or {}
            img_path_str = params.get("imagePath")
            clip_shape = str(params.get("clip_shape", "rect")).lower()
            if img_path_str and Path(str(img_path_str)).exists() and clip_shape == "rect":
                img_abs = Path(str(img_path_str)).resolve()
                rel_path = str(img_abs)
                if out_scene_dir:
                    try:
                        rel_path = os.path.relpath(img_abs, out_scene_dir.resolve())
                    except ValueError:
                        rel_path = str(img_abs)
                asset_key = f"img_{b['id']}"
                assets[asset_key] = {"role": "input_rgb", "path": rel_path}
                show_border = bool(params.get("border", True))
                pad = 2.0 if show_border else 0.0
                nodes.append(
                    {
                        "id": f"image_{b['id']}",
                        "name": f"Image: {b['id']}",
                        "type": "image",
                        "x": round(b["x"] + pad, 2),
                        "y": round(b["y"] + pad, 2),
                        "w": round(max(4.0, b["w"] - 2 * pad), 2),
                        "h": round(max(4.0, b["h"] - 2 * pad), 2),
                        "asset": asset_key,
                        "fit": "cover",
                    }
                )
                if show_border:
                    nodes.append(
                        {
                            "id": f"image_border_{b['id']}",
                            "name": f"Image Border: {b['id']}",
                            "type": "rect",
                            "x": round(b["x"] + pad, 2),
                            "y": round(b["y"] + pad, 2),
                            "w": round(max(4.0, b["w"] - 2 * pad), 2),
                            "h": round(max(4.0, b["h"] - 2 * pad), 2),
                            "fill": "none",
                            "stroke": _safe_hex((b.get("theme") or {}).get("stroke"), "#334155"),
                            "r": float(params.get("radius", 6.0)),
                            "sw": 1.5,
                        }
                    )
                emitted_native = True

        if not emitted_native:
            clean_svg, text_nodes = _split_svg_text_nodes(
                b["standaloneSvg"],
                box_x=float(b["x"]),
                box_y=float(b["y"]),
                box_w=float(b["w"]),
                box_h=float(b["h"]),
                id_prefix=f"brick_{b['id']}",
                family=family,
            )
            if clean_svg:
                nodes.append(
                    {
                        "id": f"brick_{b['id']}",
                        "name": f"{b['brick']} ({b['id']})",
                        "type": "svg",
                        "x": b["x"],
                        "y": b["y"],
                        "w": b["w"],
                        "h": b["h"],
                        "svg": clean_svg,
                        "sourceRef": f"figbricks:{b['brick']}",
                    }
                )
            nodes.extend(text_nodes)

        if b.get("caption"):
            cap_w = max(b["w"] + 40.0, len(str(b["caption"])) * 7.5 + 16.0)
            nodes.append(
                {
                    "id": f"caption_{b['id']}",
                    "name": f"Caption: {b['caption']}",
                    "type": "text",
                    "x": b["x"] + b["w"] / 2.0 - cap_w / 2.0,
                    "y": b["y"] + b["h"] + b["captionOffset"] - 10.0,
                    "w": cap_w,
                    "h": 20.0,
                    "text": str(b["caption"]),
                    "size": 11.5,
                    "family": family,
                    "weight": "Bold",
                    "color": _safe_hex(base_theme.get("text"), "#0F172A"),
                    "align": "center",
                    "valign": "middle",
                }
            )

    # 3. Connectors -> pure vector overlay svg node (explicit <polygon> arrowheads, zero <marker>) + native edge labels
    if report["connectors"]:
        paths: list[str] = []
        arrowheads: list[str] = []
        for idx, c in enumerate(report["connectors"], start=1):
            col = c["color"]
            dash = ""
            if c["style"] == "dashed":
                dash = ' stroke-dasharray="6 4"'
            elif c["style"] == "dotted":
                dash = ' stroke-dasharray="2 3"'
            paths.append(
                f'  <path d="{c["d"]}" fill="none" stroke="{col}" stroke-width="{c["strokeWidth"]:.2f}" '
                f'stroke-linecap="round" stroke-linejoin="round"{dash}/>'
            )
            ep = _path_endpoints(c["d"])
            if ep:
                start_pt, start_dir, end_pt, end_dir = ep
                if c["arrowEnd"]:
                    poly = _arrowhead_polygon(end_pt, end_dir, float(c["strokeWidth"]), col)
                    if poly:
                        arrowheads.append(poly)
                if c["arrowStart"]:
                    poly = _arrowhead_polygon(start_pt, (-start_dir[0], -start_dir[1]), float(c["strokeWidth"]), col)
                    if poly:
                        arrowheads.append(poly)

        conn_svg_str = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw:.2f}" height="{ch:.2f}" viewBox="0 0 {cw:.2f} {ch:.2f}">\n'
            + "\n".join(paths + arrowheads)
            + "\n</svg>"
        )
        nodes.append(
            {
                "id": "connectors_layer",
                "name": "Connectors Layer",
                "type": "svg",
                "x": 0.0,
                "y": 0.0,
                "w": cw,
                "h": ch,
                "svg": conn_svg_str,
            }
        )
        for idx, c in enumerate(report["connectors"], start=1):
            if c.get("label"):
                lx, ly = c["labelPos"]
                lw = max(40.0, len(str(c["label"])) * 7.0 + 16.0)
                nodes.append(
                    {
                        "id": f"conn_label_{idx}",
                        "name": f"Edge Label: {c['label']}",
                        "type": "text",
                        "x": lx - lw / 2.0,
                        "y": ly - 10.0,
                        "w": lw,
                        "h": 20.0,
                        "text": str(c["label"]),
                        "size": 10.5,
                        "family": family,
                        "weight": "Bold",
                        "color": _safe_hex(c["color"], "#1E293B"),
                        "align": "center",
                        "valign": "middle",
                    }
                )

    # 4. Free annotations -> native editable text nodes (with `runs` for math) or crisp svg for mathBlock / pill spans
    font_css = base_theme.get("font_family", "Arial, Helvetica, sans-serif")
    for idx, ann in enumerate(report["annotations"], start=1):
        aid = ann.get("id", f"annotation_{idx}")
        if ann.get("mathBlock") or ann.get("spans"):
            frag = "\n".join(
                _render_rich_annotation(ann, aid=aid, font=font_css, default_color=base_theme["text"])
            )
            svg_wrap = (
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw:.2f}" height="{ch:.2f}" viewBox="0 0 {cw:.2f} {ch:.2f}">\n'
                f"{frag}\n</svg>"
            )
            clean_svg, text_nodes = _split_svg_text_nodes(
                svg_wrap,
                box_x=0.0,
                box_y=0.0,
                box_w=cw,
                box_h=ch,
                id_prefix=aid,
                family=family,
            )
            if clean_svg:
                nodes.append(
                    {
                        "id": aid,
                        "name": f"Rich Annotation: {aid}",
                        "type": "svg",
                        "x": 0.0,
                        "y": 0.0,
                        "w": cw,
                        "h": ch,
                        "svg": clean_svg,
                    }
                )
            nodes.extend(text_nodes)
            continue

        ax, ay = float(ann["x"]), float(ann["y"])
        size = float(ann.get("size", 13.0))
        raw_txt = str(ann.get("text", ""))
        plain_txt, runs = _parse_math_runs(raw_txt, size) if ann.get("math") else (raw_txt, [])
        tw = max(80.0, len(plain_txt) * size * 0.65 + 20.0)
        align_map = {"start": "left", "middle": "center", "end": "right"}
        align = align_map.get(str(ann.get("align", "middle")), "center")
        x_box = ax if align == "left" else (ax - tw if align == "right" else ax - tw / 2.0)
        weight = (
            "Bold Italic"
            if (ann.get("weight") == "bold" and ann.get("italic"))
            else ("Bold" if ann.get("weight") == "bold" else ("Italic" if ann.get("italic") else "Regular"))
        )
        tnode: dict[str, Any] = {
            "id": aid,
            "name": f"Text: {plain_txt}",
            "type": "text",
            "x": x_box,
            "y": ay - size * 0.8,
            "w": tw,
            "h": size * 1.6,
            "text": plain_txt,
            "size": size,
            "family": family,
            "weight": weight,
            "color": _safe_hex(ann.get("color") or base_theme.get("text"), "#0F172A"),
            "align": align,
            "valign": "middle",
        }
        if runs:
            tnode["runs"] = runs
        nodes.append(tnode)

    scene: dict[str, Any] = {
        "version": 1,
        "projectId": str(spec["id"]),
        "name": str(spec["title"]),
        "width": cw,
        "height": ch,
        "background": _safe_hex(bg, "#ffffff", allow_none=True),
        "typographyPolicy": {
            "minEditorFontSize": 10,
            "defaultFamily": family,
            "preset": "cvpr_sans",
        },
        "nodes": nodes,
        "metadata": {
            "source": "figbricks",
            "nativePrimitives": native_primitives,
            "brickCount": len(report["bricks"]),
            "connectorCount": len(report["connectors"]),
        },
    }
    if assets:
        scene["assets"] = assets
    if target_width is not None and float(target_width) > 0 and cw > 0:
        _scale_scene_uniformly(scene, float(target_width) / float(cw))
    return scene


def _scale_scene_uniformly(scene: dict[str, Any], sf: float) -> None:
    """Uniformly scale a scene.json v1 canvas, coordinates, radii, strokes, and font sizes by `sf`.

    Allows compact FigBricks assemblies (e.g., 1200px wide, 13px labels) to map seamlessly
    onto FigSmith's standard canvas & print-typography scale (e.g., 1600px wide, ~17px labels)
    while keeping SVG `viewBox` geometry 100% lossless.
    """
    if abs(sf - 1.0) < 1e-4:
        return
    scene["width"] = round(float(scene["width"]) * sf, 2)
    scene["height"] = round(float(scene["height"]) * sf, 2)
    policy = scene.get("typographyPolicy")
    if isinstance(policy, dict) and "minEditorFontSize" in policy:
        policy["minEditorFontSize"] = round(float(policy["minEditorFontSize"]) * sf, 1)
    meta = scene.setdefault("metadata", {})
    meta["scaleFactor"] = round(sf, 4)

    for node in scene.get("nodes", []):
        for key in ("x", "y", "w", "h"):
            if key in node and isinstance(node[key], (int, float)):
                node[key] = round(float(node[key]) * sf, 2)
        ntype = node.get("type")
        if ntype == "rect":
            for key in ("r", "sw"):
                if key in node and isinstance(node[key], (int, float)):
                    node[key] = round(float(node[key]) * sf, 2)
            if isinstance(node.get("dash"), str) and node["dash"].strip():
                parts = [f"{round(float(tok) * sf, 2):g}" for tok in node["dash"].split()]
                node["dash"] = " ".join(parts)
        elif ntype == "text":
            if isinstance(node.get("size"), (int, float)):
                node["size"] = round(float(node["size"]) * sf, 1)
            if isinstance(node.get("lineHeight"), (int, float)):
                node["lineHeight"] = round(float(node["lineHeight"]) * sf, 2)
            if isinstance(node.get("center"), list) and len(node["center"]) == 2:
                node["center"] = [round(float(node["center"][0]) * sf, 2), round(float(node["center"][1]) * sf, 2)]
            for run in node.get("runs") or []:
                if isinstance(run.get("size"), (int, float)):
                    run["size"] = round(float(run["size"]) * sf, 1)
        elif ntype == "svg" and isinstance(node.get("svg"), str):
            # Keep original viewBox intact so vector geometry scales cleanly to new (w, h)
            svg_s = node["svg"]
            svg_s = re.sub(r'(\bwidth=")[^"]+(")', rf'\g<1>{node["w"]:.2f}\2', svg_s, count=1)
            svg_s = re.sub(r'(\bheight=")[^"]+(")', rf'\g<1>{node["h"]:.2f}\2', svg_s, count=1)
            node["svg"] = svg_s


def main() -> int:
    parser = argparse.ArgumentParser(description="Export FigBricks assembly.json to FigSmith scene.json v1.")
    parser.add_argument("assembly_json", help="Path to assembly.json")
    parser.add_argument("--library", help="Optional override built-in library directory")
    parser.add_argument("--user-library", help="Optional override user overlay library directory")
    parser.add_argument("--out-scene", required=True, help="Output scene.json path")
    parser.add_argument(
        "--target-width",
        type=float,
        default=None,
        help="Optional target scene width in FigSmith canvas units (e.g. 1600 for CVPR double-column, 1400 for NeurIPS, 840 for single-column) to scale canvas & typography uniformly.",
    )
    parser.add_argument(
        "--pure-svg-bricks",
        action="store_true",
        help="Emit all bricks as SVG nodes instead of Native-First rect/text/image nodes.",
    )
    args = parser.parse_args()

    asm_path = Path(args.assembly_json).resolve()
    spec = json.loads(asm_path.read_text(encoding="utf-8"))
    library_dir, user_library_dir = resolve_library_layers(args.library, args.user_library)
    out_path = Path(args.out_scene).resolve()

    scene = assembly_to_scene_v1(
        spec,
        library_dir=library_dir,
        user_library_dir=user_library_dir,
        base_dir=asm_path.parent,
        out_scene_dir=out_path.parent,
        native_primitives=not args.pure_svg_bricks,
        target_width=args.target_width,
    )
    scene.setdefault("metadata", {})["sourceAssembly"] = asm_path.name
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(scene, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    n_rect = sum(1 for n in scene["nodes"] if n["type"] == "rect")
    n_text = sum(1 for n in scene["nodes"] if n["type"] == "text")
    n_img = sum(1 for n in scene["nodes"] if n["type"] == "image")
    n_svg = sum(1 for n in scene["nodes"] if n["type"] == "svg")
    print(
        f"Exported FigSmith scene.json v1: {out_path} "
        f"({len(scene['nodes'])} nodes: {n_rect} rect, {n_text} text, {n_img} image, {n_svg} svg)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
