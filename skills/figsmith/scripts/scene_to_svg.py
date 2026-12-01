#!/usr/bin/env python3
"""Compile FigSmith Scene IR v1 (scene.json) into a standalone publication-grade SVG.

Pure Python standard library core (optional Pillow only for raster image crops).
Supports:
- Solid fills, linear gradients (vertical/horizontal), dashed strokes, opacity
- Multi-line text with alignment, rotation, and styled subscript/superscript runs
- Embedded inline SVG primitives with automatic internal ID namespacing
- Genuine raster images (input_rgb / output_result) embedded as base64 data URIs
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import mimetypes
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)

FONT_FALLBACK_STACKS = {
    "Arial": "Arial, Helvetica, Liberation Sans, DejaVu Sans, sans-serif",
    "Helvetica": "Helvetica, Arial, Liberation Sans, DejaVu Sans, sans-serif",
    "Times New Roman": "Times New Roman, Times, Liberation Serif, DejaVu Serif, serif",
}


def _fmt_num(val: float) -> str:
    if abs(val - round(val)) < 1e-6:
        return str(int(round(val)))
    return f"{val:.2f}".rstrip("0").rstrip(".")


def _font_stack(family: str) -> str:
    return FONT_FALLBACK_STACKS.get(family, f"{family}, Arial, sans-serif")


def _weight_to_svg(weight: str) -> tuple[str, str]:
    w = weight.lower()
    font_weight = "700" if "bold" in w else "400"
    font_style = "italic" if "italic" in w else "normal"
    return font_weight, font_style


def _namespace_inline_svg(svg_str: str, prefix: str) -> ET.Element:
    """Parse inline SVG and prefix all internal ids + url(#...) refs to prevent collisions."""
    root = ET.fromstring(svg_str)
    id_map: dict[str, str] = {}
    for elem in root.iter():
        orig_id = elem.attrib.get("id")
        if orig_id:
            new_id = f"{prefix}_{orig_id}"
            id_map[orig_id] = new_id
            elem.attrib["id"] = new_id

    if id_map:
        url_pattern = re.compile(r"url\(#([^)]+)\)")
        for elem in root.iter():
            for attr_k, attr_v in list(elem.attrib.items()):
                if "url(#" in attr_v:
                    elem.attrib[attr_k] = url_pattern.sub(
                        lambda m: f"url(#{id_map.get(m.group(1), m.group(1))})",
                        attr_v,
                    )
    return root


def _build_line_segments(
    line_text: str,
    line_start_idx: int,
    runs: list[dict[str, Any]],
    base_size: float,
    base_weight: str,
    base_color: str,
    base_family: str,
) -> list[dict[str, Any]]:
    """Split a single line into contiguous styled run segments."""
    if not line_text:
        return []

    line_end = line_start_idx + len(line_text)
    boundaries = {0, len(line_text)}
    active_runs: list[tuple[int, int, dict[str, Any]]] = []

    for r in runs:
        rs = max(line_start_idx, int(r["start"]))
        re_ = min(line_end, int(r["start"]) + int(r["length"]))
        if rs < re_:
            boundaries.add(rs - line_start_idx)
            boundaries.add(re_ - line_start_idx)
            active_runs.append((rs - line_start_idx, re_ - line_start_idx, r))

    sorted_bounds = sorted(boundaries)
    segments: list[dict[str, Any]] = []
    for a, b in zip(sorted_bounds[:-1], sorted_bounds[1:]):
        seg = {
            "text": line_text[a:b],
            "size": base_size,
            "weight": base_weight,
            "color": base_color,
            "family": base_family,
            "baseline": 0.0,
        }
        for rs, re_, r in active_runs:
            if rs <= a and b <= re_:
                if "size" in r:
                    seg["size"] = float(r["size"])
                if "weight" in r:
                    seg["weight"] = str(r["weight"])
                if "color" in r:
                    seg["color"] = str(r["color"])
                if "family" in r:
                    seg["family"] = str(r["family"])
                if "baseline" in r:
                    seg["baseline"] = float(r["baseline"])
        segments.append(seg)
    return segments


def _encode_image_asset(
    asset_def: dict[str, Any],
    base_dir: Path,
) -> tuple[str | None, str | None]:
    """Return (data_uri, error_note) for an image asset."""
    rel_path = asset_def.get("path")
    if not rel_path:
        return None, "no path provided"
    img_path = Path(rel_path)
    if not img_path.is_absolute():
        candidate = base_dir / img_path
        if candidate.exists():
            img_path = candidate
    if not img_path.exists():
        return None, f"missing file: {rel_path}"

    crop = asset_def.get("crop")
    if crop:
        try:
            from PIL import Image  # type: ignore

            with Image.open(img_path) as im:
                cropped = im.crop(tuple(int(round(v)) for v in crop))
                buf = io.BytesIO()
                cropped.save(buf, format="PNG")
                b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                return f"data:image/png;base64,{b64}", None
        except ImportError:
            pass

    mime, _ = mimetypes.guess_type(str(img_path))
    mime = mime or "image/png"
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}", None


def compile_scene_to_svg(scene: dict[str, Any], base_dir: Path | None = None) -> str:
    base_dir = base_dir or Path.cwd()
    width = float(scene["width"])
    height = float(scene["height"])
    bg = scene.get("background", "#ffffff")
    policy = scene.get("typographyPolicy") or {}
    default_family = str(policy.get("defaultFamily", "Arial"))
    assets = scene.get("assets") or {}

    defs_parts: list[str] = []
    body_parts: list[str] = []

    if bg and bg != "none":
        body_parts.append(
            f'  <rect id="_canvas_bg" x="0" y="0" width="{_fmt_num(width)}" height="{_fmt_num(height)}" fill="{bg}"/>'
        )

    for idx, node in enumerate(scene.get("nodes", [])):
        nid = escape(str(node["id"]))
        ntype = node["type"]
        x = float(node["x"])
        y = float(node["y"])
        w = float(node["w"])
        h = float(node["h"])
        opacity = node.get("opacity")
        op_attr = f' opacity="{_fmt_num(float(opacity))}"' if opacity is not None and float(opacity) < 1.0 else ""

        if ntype == "rect":
            fill = node.get("fill", "none")
            fill_attr = "none"
            if isinstance(fill, dict) and fill.get("type") == "linear":
                grad_id = f"grad_{idx}_{re.sub(r'[^A-Za-z0-9_-]', '_', str(node['id']))}"
                x2, y2 = ("0%", "100%") if fill.get("direction") == "vertical" else ("100%", "0%")
                stops_xml = []
                for st in fill.get("stops", []):
                    off_pct = _fmt_num(float(st["offset"]) * 100.0)
                    st_op = st.get("opacity")
                    st_op_attr = f' stop-opacity="{_fmt_num(float(st_op))}"' if st_op is not None else ""
                    stops_xml.append(f'      <stop offset="{off_pct}%" stop-color="{st["color"]}"{st_op_attr}/>')
                defs_parts.append(
                    f'    <linearGradient id="{grad_id}" x1="0%" y1="0%" x2="{x2}" y2="{y2}">\n'
                    + "\n".join(stops_xml)
                    + "\n    </linearGradient>"
                )
                fill_attr = f"url(#{grad_id})"
            elif isinstance(fill, str):
                fill_attr = fill

            stroke = node.get("stroke", "none")
            sw = float(node.get("sw", 1.0)) if stroke and stroke != "none" else 0.0
            r = float(node.get("r", 0.0))
            dash = node.get("dash")

            attrs = [
                f'id="{nid}"',
                f'x="{_fmt_num(x)}"',
                f'y="{_fmt_num(y)}"',
                f'width="{_fmt_num(w)}"',
                f'height="{_fmt_num(h)}"',
                f'fill="{fill_attr}"',
            ]
            if r > 0:
                attrs.append(f'rx="{_fmt_num(r)}"')
                attrs.append(f'ry="{_fmt_num(r)}"')
            if stroke and stroke != "none":
                attrs.append(f'stroke="{stroke}"')
                attrs.append(f'stroke-width="{_fmt_num(sw)}"')
                if dash:
                    attrs.append(f'stroke-dasharray="{escape(str(dash))}"')
            if op_attr:
                attrs.append(op_attr.strip())
            body_parts.append(f'  <rect {" ".join(attrs)}/>')

        elif ntype == "text":
            txt = str(node.get("text", ""))
            size = float(node.get("size", 16))
            family = str(node.get("family", default_family))
            weight = str(node.get("weight", "Regular"))
            color = str(node.get("color", "#1E293B"))
            align = str(node.get("align", "left"))
            valign = str(node.get("valign", "middle"))
            line_height = float(node.get("lineHeight", size * 1.25))
            runs = node.get("runs") or []
            angle = node.get("angle")

            anchor_map = {"left": "start", "center": "middle", "right": "end"}
            anchor = anchor_map.get(align, "start")
            if align == "center":
                tx = x + w / 2.0
            elif align == "right":
                tx = x + w
            else:
                tx = x

            lines = txt.split("\n")
            total_text_h = len(lines) * line_height
            if valign == "top":
                first_y = y + size * 0.85
            elif valign == "bottom":
                first_y = y + h - total_text_h + size * 0.85
            else:
                first_y = y + (h - total_text_h) / 2.0 + size * 0.82

            fw, fs = _weight_to_svg(weight)
            transform_attr = ""
            if angle:
                center = node.get("center") or [x + w / 2.0, y + h / 2.0]
                transform_attr = f' transform="rotate({_fmt_num(float(angle))} {_fmt_num(float(center[0]))} {_fmt_num(float(center[1]))})"'

            text_elems: list[str] = []
            char_cursor = 0
            for line_i, line_str in enumerate(lines):
                ly = first_y + line_i * line_height
                segs = _build_line_segments(line_str, char_cursor, runs, size, weight, color, family)
                char_cursor += len(line_str) + 1

                if not segs:
                    continue

                if len(segs) == 1 and abs(segs[0]["baseline"]) < 1e-6 and segs[0]["size"] == size and segs[0]["weight"] == weight and segs[0]["color"] == color and segs[0]["family"] == family:
                    text_elems.append(
                        f'    <text x="{_fmt_num(tx)}" y="{_fmt_num(ly)}" text-anchor="{anchor}" '
                        f'font-family="{escape(_font_stack(family))}" font-size="{_fmt_num(size)}" '
                        f'font-weight="{fw}" font-style="{fs}" fill="{color}">{escape(line_str)}</text>'
                    )
                else:
                    tspans: list[str] = []
                    prev_shift = 0.0
                    for seg in segs:
                        # baseline < 0 -> subscript (shift down, positive dy); baseline > 0 -> superscript (negative dy)
                        target_shift = -seg["baseline"] * size * 0.85
                        dy = target_shift - prev_shift
                        prev_shift = target_shift
                        sfw, sfs = _weight_to_svg(seg["weight"])
                        dy_attr = f' dy="{_fmt_num(dy)}"' if abs(dy) > 1e-4 else ""
                        tspans.append(
                            f'<tspan{dy_attr} font-family="{escape(_font_stack(seg["family"]))}" '
                            f'font-size="{_fmt_num(seg["size"])}" font-weight="{sfw}" '
                            f'font-style="{sfs}" fill="{seg["color"]}">{escape(seg["text"])}</tspan>'
                        )
                    text_elems.append(
                        f'    <text x="{_fmt_num(tx)}" y="{_fmt_num(ly)}" text-anchor="{anchor}">{"".join(tspans)}</text>'
                    )

            body_parts.append(f'  <g id="{nid}"{op_attr}{transform_attr}>\n' + "\n".join(text_elems) + "\n  </g>")

        elif ntype == "svg":
            safe_prefix = f"n{idx}_{re.sub(r'[^A-Za-z0-9_-]', '_', str(node['id']))}"
            inner_root = _namespace_inline_svg(str(node["svg"]), safe_prefix)
            inner_root.attrib["id"] = str(node["id"])
            inner_root.attrib["x"] = _fmt_num(x)
            inner_root.attrib["y"] = _fmt_num(y)
            inner_root.attrib["width"] = _fmt_num(w)
            inner_root.attrib["height"] = _fmt_num(h)
            if opacity is not None and float(opacity) < 1.0:
                inner_root.attrib["opacity"] = _fmt_num(float(opacity))
            serialized = ET.tostring(inner_root, encoding="unicode")
            # Strip redundant xmlns on nested <svg> for cleaner SVG
            serialized = serialized.replace(f' xmlns="{SVG_NS}"', "", 1)
            body_parts.append(f"  {serialized}")

        elif ntype == "image":
            asset_key = str(node.get("asset", ""))
            asset_def = assets.get(asset_key, {})
            fit = str(node.get("fit", "contain"))
            par_map = {"contain": "xMidYMid meet", "cover": "xMidYMid slice", "stretch": "none"}
            par = par_map.get(fit, "xMidYMid meet")

            data_uri, err = _encode_image_asset(asset_def, base_dir)
            if data_uri:
                body_parts.append(
                    f'  <image id="{nid}" x="{_fmt_num(x)}" y="{_fmt_num(y)}" width="{_fmt_num(w)}" '
                    f'height="{_fmt_num(h)}" href="{data_uri}" preserveAspectRatio="{par}"{op_attr}/>'
                )
            else:
                # Render explicit placeholder so missing local RGB assets never fail silently
                label = escape(f"[Image: {asset_key} ({err})]")
                body_parts.append(
                    f'  <g id="{nid}"{op_attr}>\n'
                    f'    <rect x="{_fmt_num(x)}" y="{_fmt_num(y)}" width="{_fmt_num(w)}" height="{_fmt_num(h)}" '
                    f'fill="#F1F5F9" stroke="#94A3B8" stroke-width="1.5" stroke-dasharray="4 3"/>\n'
                    f'    <text x="{_fmt_num(x + w / 2)}" y="{_fmt_num(y + h / 2)}" text-anchor="middle" '
                    f'dominant-baseline="middle" font-family="Arial, sans-serif" font-size="13" fill="#475569">{label}</text>\n'
                    f"  </g>"
                )

    defs_block = ""
    if defs_parts:
        defs_block = "  <defs>\n" + "\n".join(defs_parts) + "\n  </defs>\n"

    svg_doc = (
        f'<svg xmlns="{SVG_NS}" viewBox="0 0 {_fmt_num(width)} {_fmt_num(height)}" '
        f'width="{_fmt_num(width)}" height="{_fmt_num(height)}">\n'
        f"{defs_block}"
        + "\n".join(body_parts)
        + "\n</svg>\n"
    )
    return svg_doc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compile FigSmith scene.json to standalone SVG.")
    parser.add_argument("scene", type=Path, help="Input scene.json path")
    parser.add_argument("output", type=Path, help="Output .svg path")
    args = parser.parse_args(argv)

    scene = json.loads(args.scene.read_text(encoding="utf-8"))
    svg_text = compile_scene_to_svg(scene, base_dir=args.scene.resolve().parent)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(svg_text, encoding="utf-8")
    print(f"Wrote SVG ({len(svg_text):,} bytes): {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
