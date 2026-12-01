#!/usr/bin/env python3
"""Declarative SVG Figure Assembler for FigBricks.

Compiles an `assembly.json` specification into a namespace-isolated,
publication-grade editable `.svg` (and optional high-DPI `.png`).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common import (
    esc,
    infer_port_normal,
    lighten,
    load_brick_meta,
    namespace_svg_ids,
    render_svg_to_png,
    resolve_library_layers,
    resolve_port_xy,
    resolve_theme,
    strip_svg_wrapper,
    substitute_obj,
)
from render_brick import instantiate_brick


def _expand_spec_composites(
    spec: dict[str, Any],
    *,
    library_dir: Path,
    user_library_dir: Path | None = None,
    base_theme: dict[str, str],
) -> tuple[
    list[dict[str, Any]],
    list[dict[str, Any]],
    list[dict[str, Any]],
    list[dict[str, Any]],
    dict[str, tuple[tuple[float, float, float, float], dict[str, list[float]]]],
]:
    """Expand any `kind == 'composite'` entries in `spec['bricks']` into pure Tier-1 atomic
    groups, bricks, connectors, and annotations while preserving outer composite port anchors."""
    palettes: dict[str, dict[str, str]] = spec.get("palettes") or {}
    out_groups: list[dict[str, Any]] = list(spec.get("groups") or [])
    out_bricks: list[dict[str, Any]] = []
    out_connectors: list[dict[str, Any]] = []
    out_annotations: list[dict[str, Any]] = []
    composite_anchors: dict[str, tuple[tuple[float, float, float, float], dict[str, list[float]]]] = {}

    def _expand_item(
        item: dict[str, Any],
        inherited_palette: str | None,
        inherited_overrides: dict[str, str],
        depth: int,
        seen: frozenset[str],
    ) -> None:
        inst_id = str(item["id"])
        brick_id = str(item["brick"])
        if brick_id == "raw_svg":
            cloned = dict(item)
            out_bricks.append(cloned)
            return

        meta = load_brick_meta(brick_id, library_dir, user_library_dir=user_library_dir)

        eff_palette = item.get("palette") or inherited_palette
        eff_overrides = dict(inherited_overrides)
        if isinstance(item.get("themeOverrides"), dict):
            eff_overrides.update(item["themeOverrides"])

        if meta.get("kind") != "composite":
            cloned = dict(item)
            if eff_palette:
                cloned["palette"] = eff_palette
            if eff_overrides:
                cloned["themeOverrides"] = eff_overrides
            out_bricks.append(cloned)
            return

        if depth > 4 or brick_id in seen:
            raise ValueError(f"Cyclic or overly deep composite reference: '{brick_id}'.")

        bx, by = float(item["x"]), float(item["y"])
        def_w = float(meta["defaultSize"]["w"])
        def_h = float(meta["defaultSize"]["h"])
        tw = float(item.get("w") or def_w)
        th = float(item.get("h") or def_h)
        sx = tw / def_w
        sy = th / def_h

        # Register composite outer box + ports so outer connectors snap cleanly
        composite_anchors[inst_id] = ((bx, by, tw, th), dict(meta.get("ports") or {}))

        # Resolve effective theme & params for token substitution inside recipe
        c_theme = dict(base_theme)
        if eff_palette and eff_palette in palettes:
            c_theme.update(palettes[eff_palette])
        c_theme.update(eff_overrides)

        merged_params: dict[str, Any] = {}
        for k, pspec in (meta.get("paramsSchema") or {}).items():
            if isinstance(pspec, dict) and "default" in pspec:
                merged_params[k] = pspec["default"]
            elif not isinstance(pspec, dict):
                merged_params[k] = pspec
        if isinstance(item.get("params"), dict):
            merged_params.update(item["params"])

        recipe = substitute_obj(meta.get("recipe") or {}, c_theme, merged_params)
        prefix = f"{inst_id}__"

        # 1. Child groups
        for idx, g in enumerate(recipe.get("groups") or [], start=1):
            cg = dict(g)
            cg["id"] = f"{prefix}{g.get('id', f'g{idx}')}"
            cg["x"] = bx + float(g["x"]) * sx
            cg["y"] = by + float(g["y"]) * sy
            cg["w"] = float(g["w"]) * sx
            cg["h"] = float(g["h"]) * sy
            if eff_palette and not cg.get("palette"):
                cg["palette"] = eff_palette
            out_groups.append(cg)

        # 2. Child bricks (recursive in case a composite references another composite)
        for cb in recipe.get("bricks") or []:
            child = dict(cb)
            child["id"] = f"{prefix}{cb['id']}"
            child["x"] = bx + float(cb["x"]) * sx
            child["y"] = by + float(cb["y"]) * sy
            if "w" in cb:
                child["w"] = float(cb["w"]) * sx
            if "h" in cb:
                child["h"] = float(cb["h"]) * sy
            child["_compositeParent"] = inst_id
            _expand_item(child, eff_palette, eff_overrides, depth + 1, seen | {brick_id})

        # 3. Child connectors
        for idx, cc in enumerate(recipe.get("connectors") or [], start=1):
            nc = dict(cc)
            nc["id"] = f"{prefix}{cc.get('id', f'c{idx}')}"
            for ep_key in ("from", "to"):
                ep = str(cc[ep_key])
                if "." in ep:
                    nc[ep_key] = f"{prefix}{ep}"
                elif "," in ep:
                    xs, ys = ep.split(",", 1)
                    nc[ep_key] = f"{bx + float(xs)*sx:.2f},{by + float(ys)*sy:.2f}"
            if cc.get("via"):
                nc["via"] = [[bx + float(v[0]) * sx, by + float(v[1]) * sy] for v in cc["via"]]
            out_connectors.append(nc)

        # 4. Child annotations
        for idx, ca in enumerate(recipe.get("annotations") or [], start=1):
            na = dict(ca)
            na["id"] = f"{prefix}{ca.get('id', f'a{idx}')}"
            na["x"] = bx + float(ca["x"]) * sx
            na["y"] = by + float(ca["y"]) * sy
            out_annotations.append(na)

        # 5. Optional outer caption on the composite instance itself
        if item.get("caption"):
            cap_offset = float(item.get("captionOffset", 15.0))
            out_annotations.append(
                {
                    "id": f"{prefix}caption",
                    "text": str(item["caption"]),
                    "x": bx + tw / 2.0,
                    "y": by + th + cap_offset,
                    "size": 11.5,
                    "weight": "bold",
                    "color": base_theme["text"],
                    "align": "middle",
                }
            )

    for top_brick in spec.get("bricks") or []:
        _expand_item(top_brick, None, {}, 0, frozenset())

    out_connectors.extend(spec.get("connectors") or [])
    out_annotations.extend(spec.get("annotations") or [])
    return out_groups, out_bricks, out_connectors, out_annotations, composite_anchors


MATH_TOKEN_RE = re.compile(r"([_^])(\{[^}]+\}|[A-Za-z0-9+\-*/\u0370-\u03FF]+)")


def _estimate_text_width(text: str, size: float, bold: bool = False) -> float:
    """Fast heuristic text width in SVG px (calibrated for Arial/Georgia)."""
    narrow = set("ilI1.,;:'|!()[]{} ")
    wide = set("mwMW@#%&QGO")
    w = 0.0
    for ch in text:
        if ord(ch) > 127:
            w += 0.92
        elif ch in narrow:
            w += 0.34
        elif ch in wide:
            w += 0.78
        elif ch.isupper():
            w += 0.64
        else:
            w += 0.52
    return w * size * (1.06 if bold else 1.0)


def _render_math_tspans(expr: str, size: float) -> str:
    """Convert inline `x_i`, `x_{obj}`, `k_s^T`, `b_1^{x}` into crisp SVG `<tspan>` fragments."""
    out: list[str] = []
    pos = 0
    sub_sz = max(7.0, size * 0.72)
    cur_shift = 0.0
    for m in MATH_TOKEN_RE.finditer(expr):
        if m.start() > pos:
            plain = expr[pos : m.start()]
            if abs(cur_shift) > 0.01:
                out.append(f'<tspan dy="{-cur_shift:.2f}">{esc(plain)}</tspan>')
                cur_shift = 0.0
            else:
                out.append(esc(plain))
        op = m.group(1)
        body = m.group(2)
        if body.startswith("{") and body.endswith("}"):
            body = body[1:-1]
        target_shift = (size * 0.24) if op == "_" else (-size * 0.34)
        delta = target_shift - cur_shift
        out.append(f'<tspan dy="{delta:.2f}" font-size="{sub_sz:.1f}">{esc(body)}</tspan>')
        cur_shift = target_shift
        pos = m.end()
    if pos < len(expr):
        tail = expr[pos:]
        if abs(cur_shift) > 0.01:
            out.append(f'<tspan dy="{-cur_shift:.2f}">{esc(tail)}</tspan>')
        else:
            out.append(esc(tail))
    return "".join(out)


def _render_rich_annotation(
    ann: dict[str, Any],
    *,
    aid: str,
    font: str,
    default_color: str,
) -> list[str]:
    """Render plain text, rich `spans` (with colored pill `bg`), or stacked `mathBlock`."""
    ax, ay = float(ann["x"]), float(ann["y"])
    size = float(ann.get("size", 13.0))
    color = str(ann.get("color") or default_color)
    align = str(ann.get("align", "middle"))

    # 1. Stacked Math Block (pmatrix / bmatrix / frac)
    mb = ann.get("mathBlock")
    if isinstance(mb, dict):
        kind = str(mb.get("kind", "pmatrix")).lower()
        prefix = str(mb.get("prefix", ""))
        suffix = str(mb.get("suffix", ""))
        rows = [str(r) for r in (mb.get("rows") or [])]
        mb_italic = bool(mb.get("italic", True))
        fstyle = ' font-style="italic"' if mb_italic else ""

        pref_w = (_estimate_text_width(prefix, size) + 4.0) if prefix else 0.0
        suf_w = (_estimate_text_width(suffix, size) + 4.0) if suffix else 0.0
        row_ws = [_estimate_text_width(re.sub(r"[_^{}]", "", r), size) for r in rows] or [24.0]
        inner_w = max(row_ws) + 10.0
        bracket_w = 8.0 if kind in ("pmatrix", "bmatrix") else 2.0
        total_w = pref_w + 2 * bracket_w + inner_w + suf_w
        row_step = size * 1.32
        mat_h = max(size * 1.4, len(rows) * row_step + 4.0)

        start_x = ax if align == "start" else (ax - total_w if align == "end" else ax - total_w / 2.0)
        lines = [f'  <g id="ann_{aid}" data-role="math-block">']
        cur_x = start_x
        if prefix:
            lines.append(
                f'    <text x="{cur_x:.2f}" y="{ay:.2f}" text-anchor="start" dy="0.35em" '
                f'font-family="{font}" font-size="{size:.1f}"{fstyle} fill="{color}">{_render_math_tspans(prefix, size)}</text>'
            )
            cur_x += pref_w

        mat_x0 = cur_x
        mat_x1 = cur_x + 2 * bracket_w + inner_w
        y_top = ay - mat_h / 2.0
        y_bot = ay + mat_h / 2.0
        if kind == "pmatrix":
            lx = mat_x0 + bracket_w
            rx = mat_x1 - bracket_w
            lines.append(
                f'    <path d="M {lx:.2f} {y_top:.2f} Q {mat_x0:.2f} {ay:.2f} {lx:.2f} {y_bot:.2f}" '
                f'fill="none" stroke="{color}" stroke-width="1.3" stroke-linecap="round"/>'
            )
            lines.append(
                f'    <path d="M {rx:.2f} {y_top:.2f} Q {mat_x1:.2f} {ay:.2f} {rx:.2f} {y_bot:.2f}" '
                f'fill="none" stroke="{color}" stroke-width="1.3" stroke-linecap="round"/>'
            )
        elif kind == "bmatrix":
            lx = mat_x0 + bracket_w
            rx = mat_x1 - bracket_w
            lines.append(
                f'    <path d="M {lx:.2f} {y_top:.2f} L {mat_x0+2:.2f} {y_top:.2f} L {mat_x0+2:.2f} {y_bot:.2f} L {lx:.2f} {y_bot:.2f}" '
                f'fill="none" stroke="{color}" stroke-width="1.3"/>'
            )
            lines.append(
                f'    <path d="M {rx:.2f} {y_top:.2f} L {mat_x1-2:.2f} {y_top:.2f} L {mat_x1-2:.2f} {y_bot:.2f} L {rx:.2f} {y_bot:.2f}" '
                f'fill="none" stroke="{color}" stroke-width="1.3"/>'
            )
        elif kind == "frac" and len(rows) >= 2:
            lines.append(
                f'    <line x1="{mat_x0 + 2:.2f}" y1="{ay:.2f}" x2="{mat_x1 - 2:.2f}" y2="{ay:.2f}" stroke="{color}" stroke-width="1.2"/>'
            )

        mat_cx = (mat_x0 + mat_x1) / 2.0
        start_ry = ay - (len(rows) - 1) * row_step / 2.0
        for idx, r_txt in enumerate(rows):
            ry = start_ry + idx * row_step
            lines.append(
                f'    <text x="{mat_cx:.2f}" y="{ry:.2f}" text-anchor="middle" dy="0.35em" '
                f'font-family="{font}" font-size="{size:.1f}"{fstyle} fill="{color}">{_render_math_tspans(r_txt, size)}</text>'
            )

        if suffix:
            lines.append(
                f'    <text x="{mat_x1 + 3:.2f}" y="{ay:.2f}" text-anchor="start" dy="0.35em" '
                f'font-family="{font}" font-size="{size:.1f}"{fstyle} fill="{color}">{_render_math_tspans(suffix, size)}</text>'
            )
        lines.append("  </g>")
        return lines

    # 2. Rich Inline Spans (with optional colored pill backgrounds, bold/italic, math)
    spans = ann.get("spans")
    if isinstance(spans, list) and spans:
        measured: list[tuple[dict[str, Any], float, float]] = []
        total_w = 0.0
        for sp in spans:
            stxt = str(sp.get("text", ""))
            sbold = bool(sp.get("bold", False))
            ssize = float(sp.get("size", size))
            has_bg = bool(sp.get("bg"))
            pad_x = float(sp.get("padX", 4.0 if has_bg else 0.0))
            tw = _estimate_text_width(re.sub(r"[_^{}]", "", stxt) if sp.get("math") else stxt, ssize, sbold)
            slot_w = tw + 2 * pad_x
            measured.append((sp, slot_w, pad_x))
            total_w += slot_w

        start_x = ax if align == "start" else (ax - total_w if align == "end" else ax - total_w / 2.0)
        lines = [f'  <g id="ann_{aid}" data-role="rich-text">']
        cur_x = start_x
        for sp, slot_w, pad_x in measured:
            stxt = str(sp.get("text", ""))
            ssize = float(sp.get("size", size))
            sbold = bool(sp.get("bold", False))
            sitalic = bool(sp.get("italic", False))
            scolor = str(sp.get("color") or color)
            sbg = sp.get("bg")
            sstroke = sp.get("bgStroke")
            if sbg:
                pill_h = ssize * 1.32
                st_attr = f' stroke="{sstroke}" stroke-width="0.9"' if sstroke else ""
                lines.append(
                    f'    <rect x="{cur_x:.2f}" y="{ay - pill_h/2:.2f}" width="{slot_w:.2f}" height="{pill_h:.2f}" '
                    f'rx="3" fill="{sbg}"{st_attr}/>'
                )
            fw = "700" if sbold else "400"
            fs = ' font-style="italic"' if sitalic else ""
            body = _render_math_tspans(stxt, ssize) if sp.get("math") else esc(stxt)
            tx = cur_x + slot_w / 2.0 if sbg else cur_x + pad_x
            ta = "middle" if sbg else "start"
            lines.append(
                f'    <text x="{tx:.2f}" y="{ay:.2f}" text-anchor="{ta}" dy="0.35em" '
                f'font-family="{font}" font-size="{ssize:.1f}" font-weight="{fw}"{fs} fill="{scolor}">{body}</text>'
            )
            cur_x += slot_w
        lines.append("  </g>")
        return lines

    # 3. Standard plain / inline-math annotation
    weight = "700" if ann.get("weight") == "bold" else "400"
    fstyle = ' font-style="italic"' if ann.get("italic") else ""
    raw_txt = str(ann.get("text", ""))
    body = _render_math_tspans(raw_txt, size) if ann.get("math") else esc(raw_txt)
    return [
        f'  <text id="ann_{aid}" x="{ax:.2f}" y="{ay:.2f}" text-anchor="{align}" dy="0.35em" '
        f'font-family="{font}" font-size="{size:.1f}" font-weight="{weight}"{fstyle} fill="{color}">{body}</text>'
    ]


def _parse_endpoint(
    ref: str,
    placed: dict[str, tuple[tuple[float, float, float, float], dict[str, list[float]]]],
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Resolve 'brickId.portName' or 'x,y' to ((x, y), (nx, ny))."""
    if "." in ref:
        brick_id, port_name = ref.split(".", 1)
        if brick_id not in placed:
            raise KeyError(f"Connector references unknown brick instance '{brick_id}'.")
        box, ports = placed[brick_id]
        pt = resolve_port_xy(box, ports, port_name)
        return pt, infer_port_normal(port_name)
    if "," in ref:
        xs, ys = ref.split(",", 1)
        return (float(xs.strip()), float(ys.strip())), (0.0, 0.0)
    raise ValueError(f"Invalid connector endpoint '{ref}'. Use 'brickId.port' or 'x,y'.")


def _rounded_polyline_path(points: list[tuple[float, float]], radius: float = 6.0) -> str:
    """Build an SVG path string with smooth rounded corners along a polyline."""
    # Remove duplicate consecutive points
    cleaned: list[tuple[float, float]] = []
    for p in points:
        if not cleaned or math.hypot(p[0] - cleaned[-1][0], p[1] - cleaned[-1][1]) > 0.5:
            cleaned.append(p)
    if len(cleaned) < 2:
        return ""
    if len(cleaned) == 2:
        return f"M {cleaned[0][0]:.2f} {cleaned[0][1]:.2f} L {cleaned[1][0]:.2f} {cleaned[1][1]:.2f}"

    d = [f"M {cleaned[0][0]:.2f} {cleaned[0][1]:.2f}"]
    for i in range(1, len(cleaned) - 1):
        p0 = cleaned[i - 1]
        p1 = cleaned[i]
        p2 = cleaned[i + 1]
        v1x, v1y = p0[0] - p1[0], p0[1] - p1[1]
        v2x, v2y = p2[0] - p1[0], p2[1] - p1[1]
        len1 = math.hypot(v1x, v1y)
        len2 = math.hypot(v2x, v2y)
        if len1 < 1.0 or len2 < 1.0:
            d.append(f"L {p1[0]:.2f} {p1[1]:.2f}")
            continue
        r = min(radius, len1 * 0.45, len2 * 0.45)
        a_x = p1[0] + (v1x / len1) * r
        a_y = p1[1] + (v1y / len1) * r
        b_x = p1[0] + (v2x / len2) * r
        b_y = p1[1] + (v2y / len2) * r
        d.append(f"L {a_x:.2f} {a_y:.2f} Q {p1[0]:.2f} {p1[1]:.2f} {b_x:.2f} {b_y:.2f}")
    d.append(f"L {cleaned[-1][0]:.2f} {cleaned[-1][1]:.2f}")
    return " ".join(d)


def _route_connector(
    p0: tuple[float, float],
    n0: tuple[float, float],
    p1: tuple[float, float],
    n1: tuple[float, float],
    route: str,
    via: list[list[float]] | None,
) -> tuple[str, tuple[float, float]]:
    """Compute SVG path `d` and midpoint `(mx, my)` for optional edge label."""
    if via:
        pts = [p0] + [(float(v[0]), float(v[1])) for v in via] + [p1]
        if route == "curved" and len(pts) == 3:
            mid = pts[1]
            d = f"M {p0[0]:.2f} {p0[1]:.2f} Q {mid[0]:.2f} {mid[1]:.2f} {p1[0]:.2f} {p1[1]:.2f}"
            return d, (0.25 * p0[0] + 0.5 * mid[0] + 0.25 * p1[0], 0.25 * p0[1] + 0.5 * mid[1] + 0.25 * p1[1])
        d = _rounded_polyline_path(pts)
        mid_idx = len(pts) // 2
        a, b = pts[mid_idx - 1], pts[mid_idx]
        return d, ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)

    if route == "straight":
        d = f"M {p0[0]:.2f} {p0[1]:.2f} L {p1[0]:.2f} {p1[1]:.2f}"
        return d, ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0)

    if route == "hv":
        pts = [p0, (p1[0], p0[1]), p1]
        return _rounded_polyline_path(pts), ((p0[0] + p1[0]) / 2.0, p0[1])

    if route == "vh":
        pts = [p0, (p0[0], p1[1]), p1]
        return _rounded_polyline_path(pts), (p0[0], (p0[1] + p1[1]) / 2.0)

    if route == "curved":
        dist = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        ctrl = max(24.0, min(90.0, dist * 0.4))
        c1 = (p0[0] + n0[0] * ctrl, p0[1] + n0[1] * ctrl)
        c2 = (p1[0] + n1[0] * ctrl, p1[1] + n1[1] * ctrl)
        d = f"M {p0[0]:.2f} {p0[1]:.2f} C {c1[0]:.2f} {c1[1]:.2f}, {c2[0]:.2f} {c2[1]:.2f}, {p1[0]:.2f} {p1[1]:.2f}"
        # Cubic Bezier midpoint at t=0.5
        mx = 0.125 * p0[0] + 0.375 * c1[0] + 0.375 * c2[0] + 0.125 * p1[0]
        my = 0.125 * p0[1] + 0.375 * c1[1] + 0.375 * c2[1] + 0.125 * p1[1]
        return d, (mx, my)

    # Smart orthogonal routing respecting port exit/entry directions
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    if abs(dx) < 2.0 or abs(dy) < 2.0:
        d = f"M {p0[0]:.2f} {p0[1]:.2f} L {p1[0]:.2f} {p1[1]:.2f}"
        return d, ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0)

    horiz_start = abs(n0[0]) > 0.5
    horiz_end = abs(n1[0]) > 0.5
    vert_start = abs(n0[1]) > 0.5
    vert_end = abs(n1[1]) > 0.5

    if horiz_start and horiz_end:
        mid_x = (p0[0] + p1[0]) / 2.0
        pts = [p0, (mid_x, p0[1]), (mid_x, p1[1]), p1]
        return _rounded_polyline_path(pts), (mid_x, (p0[1] + p1[1]) / 2.0)
    if vert_start and vert_end:
        mid_y = (p0[1] + p1[1]) / 2.0
        pts = [p0, (p0[0], mid_y), (p1[0], mid_y), p1]
        return _rounded_polyline_path(pts), ((p0[0] + p1[0]) / 2.0, mid_y)
    if horiz_start and vert_end:
        pts = [p0, (p1[0], p0[1]), p1]
        return _rounded_polyline_path(pts), ((p0[0] + p1[0]) / 2.0, p0[1])
    if vert_start and horiz_end:
        pts = [p0, (p0[0], p1[1]), p1]
        return _rounded_polyline_path(pts), (p0[0], (p0[1] + p1[1]) / 2.0)

    mid_x = (p0[0] + p1[0]) / 2.0
    pts = [p0, (mid_x, p0[1]), (mid_x, p1[1]), p1]
    return _rounded_polyline_path(pts), (mid_x, (p0[1] + p1[1]) / 2.0)


def compile_assembly(
    spec: dict[str, Any],
    *,
    library_dir: Path,
    user_library_dir: Path | None = None,
    base_dir: Path | None = None,
    show_ports: bool = False,
) -> tuple[str, dict[str, Any]]:
    """Compile an assembly spec into a complete standalone SVG string and compile report."""
    canvas = spec["canvas"]
    cw = float(canvas["w"])
    ch = float(canvas["h"])
    bg = str(canvas.get("background", "#FFFFFF"))

    base_theme = resolve_theme(spec.get("theme", "cvpr_blue"))
    palettes: dict[str, dict[str, str]] = spec.get("palettes") or {}
    font = base_theme.get("font_family", "Arial, Helvetica, sans-serif")

    exp_groups, exp_bricks, exp_connectors, exp_annotations, composite_anchors = _expand_spec_composites(
        spec, library_dir=library_dir, user_library_dir=user_library_dir, base_theme=base_theme
    )

    defs_lines: list[str] = []
    marker_ids: dict[str, str] = {}

    def ensure_arrow_marker(color: str) -> str:
        key = color.upper()
        if key not in marker_ids:
            mid = f"arrow_{len(marker_ids) + 1}"
            marker_ids[key] = mid
            defs_lines.append(
                f'    <marker id="{mid}" viewBox="0 0 10 10" refX="8.6" refY="5" '
                f'markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">\n'
                f'      <path d="M 1 1.4 L 9 5 L 1 8.6 L 2.8 5 Z" fill="{color}"/>\n'
                f"    </marker>"
            )
        return marker_ids[key]

    # 1. Groups / Stage Containers
    group_svg: list[str] = []
    for g in exp_groups:
        gx, gy, gw, gh = float(g["x"]), float(g["y"]), float(g["w"]), float(g["h"])
        gr = float(g.get("r", 12.0))
        g_theme = dict(base_theme)
        if g.get("palette") and g["palette"] in palettes:
            g_theme.update(palettes[g["palette"]])
        g_fill = str(g.get("fill") or lighten(g_theme["primary_light"], 0.35))
        g_stroke = str(g.get("stroke") or g_theme["primary"])
        g_dashed = bool(g.get("dashed", True))
        dash_attr = ' stroke-dasharray="6 4"' if g_dashed else ""
        fill_op = "0" if g_fill.lower() == "none" else "0.65"
        gid = esc(g.get("id", "group"))

        group_svg.append(f'  <g id="group_{gid}" data-role="group">')
        group_svg.append(
            f'    <rect x="{gx:.2f}" y="{gy:.2f}" width="{gw:.2f}" height="{gh:.2f}" '
            f'rx="{gr:.2f}" fill="{g_fill}" fill-opacity="{fill_op}" stroke="{g_stroke}" '
            f'stroke-width="1.5"{dash_attr}/>'
        )
        label = g.get("label")
        if label:
            pos = g.get("labelPosition", "top-left")
            if pos == "top-center":
                lx, ly, anchor = gx + gw / 2.0, gy + 11.0, "middle"
            elif pos == "bottom-center":
                lx, ly, anchor = gx + gw / 2.0, gy + gh - 11.0, "middle"
            else:
                lx, ly, anchor = gx + 12.0, gy + 15.0, "start"
            group_svg.append(
                f'    <text x="{lx:.2f}" y="{ly:.2f}" text-anchor="{anchor}" dy="0.35em" '
                f'font-family="{font}" font-size="11.5" font-weight="700" fill="{g_stroke}">{esc(label)}</text>'
            )
        group_svg.append("  </g>")

    # 2. Instantiate & Place Atomic Bricks (with namespace isolation)
    brick_svg: list[str] = []
    placed: dict[str, tuple[tuple[float, float, float, float], dict[str, list[float]]]] = dict(composite_anchors)
    resolved_bricks: list[dict[str, Any]] = []

    for idx, item in enumerate(exp_bricks, start=1):
        inst_id = str(item["id"])
        brick_id = str(item["brick"])
        bx, by = float(item["x"]), float(item["y"])

        b_theme = dict(base_theme)
        if item.get("palette") and item["palette"] in palettes:
            b_theme.update(palettes[item["palette"]])
        if isinstance(item.get("themeOverrides"), dict):
            b_theme.update(item["themeOverrides"])

        params = dict(item.get("params") or {})
        # Resolve relative imagePath against assembly.json directory if provided
        if base_dir and params.get("imagePath"):
            ip = Path(str(params["imagePath"]))
            if not ip.is_absolute():
                params["imagePath"] = str((base_dir / ip).resolve())

        standalone, bw, bh, ports, meta = instantiate_brick(
            brick_id,
            library_dir=library_dir,
            user_library_dir=user_library_dir,
            theme=b_theme,
            w=item.get("w"),
            h=item.get("h"),
            params=params,
        )
        prefix = f"b{idx:02d}_{inst_id}_"
        isolated = namespace_svg_ids(standalone, prefix)
        inner, vb = strip_svg_wrapper(isolated)
        vb_str = f"{vb[0]:g} {vb[1]:g} {vb[2]:g} {vb[3]:g}"

        brick_svg.append(
            f'  <g id="brick_{esc(inst_id)}" data-brick-id="{esc(brick_id)}" data-kind="{esc(meta["kind"])}">'
        )
        brick_svg.append(
            f'    <svg x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bh:.2f}" viewBox="{vb_str}">\n'
            f"{inner}\n"
            f"    </svg>"
        )
        if item.get("caption"):
            cap_offset = float(item.get("captionOffset", 15.0))
            brick_svg.append(
                f'    <text x="{bx + bw/2:.2f}" y="{by + bh + cap_offset:.2f}" text-anchor="middle" dy="0.35em" '
                f'font-family="{font}" font-size="11.5" font-weight="600" fill="{base_theme["text"]}">{esc(item["caption"])}</text>'
            )
        brick_svg.append("  </g>")

        placed[inst_id] = ((bx, by, bw, bh), ports)
        resolved_bricks.append(
            {
                "id": inst_id,
                "brick": brick_id,
                "kind": meta["kind"],
                "x": bx,
                "y": by,
                "w": bw,
                "h": bh,
                "ports": ports,
                "params": params,
                "theme": b_theme,
                "standaloneSvg": isolated,
                "caption": item.get("caption"),
                "captionOffset": float(item.get("captionOffset", 15.0)),
            }
        )

    # 3. Connectors
    conn_svg: list[str] = []
    resolved_connectors: list[dict[str, Any]] = []
    for idx, conn in enumerate(exp_connectors, start=1):
        p0, n0 = _parse_endpoint(str(conn["from"]), placed)
        p1, n1 = _parse_endpoint(str(conn["to"]), placed)
        route = str(conn.get("route", "orthogonal"))
        via = conn.get("via")
        d, mid = _route_connector(p0, n0, p1, n1, route, via)

        c_theme = dict(base_theme)
        if conn.get("palette") and conn["palette"] in palettes:
            c_theme.update(palettes[conn["palette"]])
        color = str(conn.get("color") or c_theme["stroke"])
        sw = float(conn.get("strokeWidth", 1.8))
        style = str(conn.get("style", "solid"))
        dash_attr = ""
        if style == "dashed":
            dash_attr = ' stroke-dasharray="6 4"'
        elif style == "dotted":
            dash_attr = ' stroke-dasharray="2 3"'

        arrow_end = bool(conn.get("arrowEnd", True))
        arrow_start = bool(conn.get("arrowStart", False))
        marker_attrs = ""
        if arrow_end:
            m_id = ensure_arrow_marker(color)
            marker_attrs += f' marker-end="url(#{m_id})"'
        if arrow_start:
            m_id = ensure_arrow_marker(color)
            marker_attrs += f' marker-start="url(#{m_id})"'

        cid = esc(conn.get("id", f"conn_{idx}"))
        conn_svg.append(f'  <g id="connector_{cid}" data-role="connector">')
        conn_svg.append(
            f'    <path d="{d}" fill="none" stroke="{color}" stroke-width="{sw:.2f}" '
            f'stroke-linecap="round" stroke-linejoin="round"{dash_attr}{marker_attrs}/>'
        )
        label = conn.get("label")
        lx, ly = mid
        if label:
            off = conn.get("labelOffset") or [0.0, -10.0]
            lx = mid[0] + float(off[0])
            ly = mid[1] + float(off[1])
            pill_w = max(24.0, len(str(label)) * 6.4 + 10.0)
            pill_h = 16.0
            conn_svg.append(
                f'    <rect x="{lx - pill_w/2:.2f}" y="{ly - pill_h/2:.2f}" width="{pill_w:.2f}" height="{pill_h:.2f}" '
                f'rx="4" fill="#FFFFFF" fill-opacity="0.92"/>'
            )
            conn_svg.append(
                f'    <text x="{lx:.2f}" y="{ly:.2f}" text-anchor="middle" dy="0.35em" '
                f'font-family="{font}" font-size="10.5" font-weight="600" fill="{color}">{esc(label)}</text>'
            )
        conn_svg.append("  </g>")
        resolved_connectors.append(
            {
                "id": conn.get("id", f"conn_{idx}"),
                "d": d,
                "color": color,
                "strokeWidth": sw,
                "style": style,
                "arrowEnd": arrow_end,
                "arrowStart": arrow_start,
                "label": label,
                "labelPos": [lx, ly],
            }
        )

    # 4. Free Annotations (plain, inline math, rich spans with pill highlights, or stacked mathBlock)
    ann_svg: list[str] = []
    for idx, ann in enumerate(exp_annotations, start=1):
        aid = esc(ann.get("id", f"ann_{idx}"))
        ann_svg.extend(_render_rich_annotation(ann, aid=aid, font=font, default_color=base_theme["text"]))

    # 5. Optional QA Port Overlay
    debug_svg: list[str] = []
    if show_ports:
        debug_svg.append('  <g id="qa_port_overlay">')
        for inst_id, (box, ports) in placed.items():
            bx, by, bw, bh = box
            debug_svg.append(
                f'    <rect x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bh:.2f}" '
                f'fill="none" stroke="#EF4444" stroke-width="0.8" stroke-dasharray="3 2"/>'
            )
            for pname, uv in ports.items():
                px, py = bx + uv[0] * bw, by + uv[1] * bh
                debug_svg.append(f'    <circle cx="{px:.2f}" cy="{py:.2f}" r="2.6" fill="#EF4444"/>')
        debug_svg.append("  </g>")

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw:.2f}" height="{ch:.2f}" viewBox="0 0 {cw:.2f} {ch:.2f}">',
        f"  <title>{esc(spec.get('title', spec.get('id', 'FigBricks Assembly')))}</title>",
    ]
    if defs_lines:
        lines.append("  <defs>")
        lines.extend(defs_lines)
        lines.append("  </defs>")
    if bg.lower() != "none":
        lines.append(f'  <rect id="canvas_bg" x="0" y="0" width="{cw:.2f}" height="{ch:.2f}" fill="{bg}"/>')
    lines.extend(group_svg)
    lines.extend(brick_svg)
    lines.extend(conn_svg)
    lines.extend(ann_svg)
    lines.extend(debug_svg)
    lines.append("</svg>")

    report = {
        "canvas": {"w": cw, "h": ch, "background": bg},
        "theme": base_theme,
        "bricks": resolved_bricks,
        "connectors": resolved_connectors,
        "groups": exp_groups,
        "annotations": exp_annotations,
    }
    return "\n".join(lines), report


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile an assembly.json into editable SVG + optional PNG.")
    parser.add_argument("assembly_json", help="Path to assembly.json")
    parser.add_argument("--library", help="Optional override built-in library directory")
    parser.add_argument("--user-library", help="Optional override user overlay library directory")
    parser.add_argument("--out-svg", required=True, help="Output assembled SVG path")
    parser.add_argument("--out-png", help="Optional high-DPI PNG preview path")
    parser.add_argument("--scale", type=float, default=2.0, help="PNG scale factor (default 2.0)")
    parser.add_argument("--show-ports", action="store_true", help="Overlay brick bounds and ports for QA")
    args = parser.parse_args()

    asm_path = Path(args.assembly_json).resolve()
    spec = json.loads(asm_path.read_text(encoding="utf-8"))
    library_dir, user_library_dir = resolve_library_layers(args.library, args.user_library)

    svg_text, report = compile_assembly(
        spec,
        library_dir=library_dir,
        user_library_dir=user_library_dir,
        base_dir=asm_path.parent,
        show_ports=args.show_ports,
    )
    out_svg = Path(args.out_svg)
    out_svg.parent.mkdir(parents=True, exist_ok=True)
    out_svg.write_text(svg_text, encoding="utf-8")
    print(
        f"Assembled SVG: {out_svg} ({report['canvas']['w']:.0f}x{report['canvas']['h']:.0f}, "
        f"{len(report['bricks'])} bricks, {len(report['connectors'])} connectors)"
    )

    if args.out_png:
        out_png = render_svg_to_png(
            svg_text,
            Path(args.out_png),
            scale=args.scale,
            background=report["canvas"]["background"],
        )
        print(f"Rendered PNG: {out_png}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
