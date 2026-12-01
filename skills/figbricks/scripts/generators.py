#!/usr/bin/env python3
"""Atomic Parametric SVG generators for FigBricks.

Every built-in generator represents a single, indivisible geometric primitive
(Layer 1 Atom). Multi-element structures (LoRA pairs, Conv|BN pairs, FPN
pyramids, 3D tensor stacks, token sequences, feature banks) are modeled as
Layer 2 Composite Recipes in `library/composites/*.composite.json` composed
strictly out of these atoms!

Custom indivisible parametric atoms placed in `<library_dir>/parametric/custom/<name>.py`
exporting `generate(w, h, params, theme) -> tuple[str, dict[str, list[float]]]`
are automatically discovered and loaded.
"""

from __future__ import annotations

import base64
import importlib.util
import math
import mimetypes
from pathlib import Path
from typing import Any, Callable

from common import darken, esc, lighten, mix_hex

GeneratorFn = Callable[[float, float, dict[str, Any], dict[str, str]], tuple[str, dict[str, list[float]]]]


def _font(theme: dict[str, str]) -> str:
    return theme.get("font_family", "Arial, Helvetica, sans-serif")


def _wrap_svg(w: float, h: float, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{w:.2f}" height="{h:.2f}" viewBox="0 0 {w:.2f} {h:.2f}">\n'
        f"{body}\n"
        f"</svg>"
    )


def _format_math(expr: str, sub_size: float = 9.0, dy: float = 3.0) -> str:
    """Format simple subscript expressions like A_inv or L_seg into SVG <tspan>."""
    if "_" in expr and expr.count("_") == 1:
        base, sub = expr.split("_", 1)
        if base and sub:
            return f'{esc(base)}<tspan dy="{dy:.1f}" font-size="{sub_size:.1f}">{esc(sub)}</tspan>'
    return esc(expr)


def gen_rect_block(
    w: float, h: float, params: dict[str, Any], theme: dict[str, str]
) -> tuple[str, dict[str, list[float]]]:
    """Universal atomic rectangle/pill/header box with horizontal OR 90-deg vertical text."""
    title = str(params.get("title", ""))
    subtitle = str(params.get("subtitle", ""))
    badge = str(params.get("badge", ""))
    variant = str(params.get("variant", "card")).lower()  # card, header, pill
    orientation = str(params.get("orientation", "horizontal")).lower()  # horizontal, vertical
    fill = str(params.get("fill") or theme["primary_light"])
    stroke = str(params.get("stroke") or theme["primary"])
    r = float(params.get("radius", h / 2.0 if variant == "pill" else 8.0))
    stroke_w = float(params.get("stroke_width", 1.6))
    font_size = float(params.get("font_size", 13.0))
    italic = bool(params.get("italic", False))
    math_sub = bool(params.get("math", False))
    bold = bool(params.get("bold", True))
    sub_bold = bool(params.get("subtitle_bold", False))
    sub_color = str(params.get("subtitle_color") or (theme["text"] if sub_bold else theme["muted"]))

    pad = 1.5
    bw, bh = max(2.0, w - 2 * pad), max(2.0, h - 2 * pad)
    parts: list[str] = []
    fstyle = ' font-style="italic"' if italic else ""
    fweight = "700" if bold else "500"
    rendered_title = _format_math(title, max(7.5, font_size * 0.72)) if math_sub else esc(title)

    if variant == "header":
        header_h = min(24.0, bh * 0.36)
        clip_id = "mod_clip"
        parts.extend([
            "  <defs>",
            f'    <clipPath id="{clip_id}"><rect x="{pad:.2f}" y="{pad:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="{r:.2f}"/></clipPath>',
            "  </defs>",
            f'  <rect x="{pad:.2f}" y="{pad:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="{r:.2f}" fill="{theme["white"]}" stroke="{stroke}" stroke-width="{stroke_w:.2f}"/>',
            f'  <rect x="{pad:.2f}" y="{pad:.2f}" width="{bw:.2f}" height="{header_h:.2f}" fill="{stroke}" clip-path="url(#{clip_id})"/>',
            f'  <text x="{w/2:.2f}" y="{pad + header_h/2:.2f}" text-anchor="middle" dy="0.35em" '
            f'font-family="{_font(theme)}" font-size="{max(10.5, font_size - 1.5):.1f}" font-weight="700"{fstyle} fill="{theme["white"]}">{rendered_title}</text>',
        ])
        if subtitle:
            body_cy = pad + header_h + (bh - header_h) / 2.0
            lines = subtitle.split("\n")
            line_step = 14.5
            start_y = body_cy - (len(lines) - 1) * line_step / 2.0
            for idx, ln in enumerate(lines):
                parts.append(
                    f'  <text x="{w/2:.2f}" y="{start_y + idx*line_step:.2f}" text-anchor="middle" dy="0.35em" '
                    f'font-family="{_font(theme)}" font-size="{max(10.0, font_size - 2.0):.1f}" fill="{theme["text"]}">{esc(ln)}</text>'
                )
    else:
        parts.append(
            f'  <rect x="{pad:.2f}" y="{pad:.2f}" width="{bw:.2f}" height="{bh:.2f}" '
            f'rx="{r:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w:.2f}"/>'
        )
        cx, cy = w / 2.0, h / 2.0
        is_vert = orientation in ("vertical", "vertical_down", "vertical_up")
        vert_angle = -90 if orientation == "vertical_up" else 90
        rot_attr = f' transform="rotate({vert_angle} {cx:.2f} {cy:.2f})"' if is_vert else ""
        if subtitle and not is_vert:
            sub_weight = "700" if sub_bold else "400"
            sub_size = font_size if sub_bold else max(9.5, font_size - 2.5)
            parts.append(
                f'  <text x="{cx:.2f}" y="{cy - 8.5:.2f}" text-anchor="middle" dy="0.35em" '
                f'font-family="{_font(theme)}" font-size="{font_size:.1f}" font-weight="{fweight}"{fstyle} fill="{theme["text"]}">{rendered_title}</text>'
            )
            parts.append(
                f'  <text x="{cx:.2f}" y="{cy + 9.5:.2f}" text-anchor="middle" dy="0.35em" '
                f'font-family="{_font(theme)}" font-size="{sub_size:.1f}" font-weight="{sub_weight}" fill="{sub_color}">{esc(subtitle)}</text>'
            )
        elif title:
            lines = title.split("\n")
            if len(lines) > 1:
                step = font_size * 1.18
                if is_vert:
                    start_x = cx - (len(lines) - 1) * step / 2.0
                    for idx, ln in enumerate(lines):
                        lx = start_x + idx * step
                        rt = _format_math(ln, max(7.5, font_size * 0.72)) if math_sub else esc(ln)
                        parts.append(
                            f'  <text x="{lx:.2f}" y="{cy:.2f}" text-anchor="middle" dy="0.35em" '
                            f'transform="rotate({vert_angle} {lx:.2f} {cy:.2f})" '
                            f'font-family="{_font(theme)}" font-size="{font_size:.1f}" font-weight="{fweight}"{fstyle} fill="{theme["text"]}">{rt}</text>'
                        )
                else:
                    start_y = cy - (len(lines) - 1) * step / 2.0
                    for idx, ln in enumerate(lines):
                        ly = start_y + idx * step
                        rt = _format_math(ln, max(7.5, font_size * 0.72)) if math_sub else esc(ln)
                        parts.append(
                            f'  <text x="{cx:.2f}" y="{ly:.2f}" text-anchor="middle" dy="0.35em" '
                            f'font-family="{_font(theme)}" font-size="{font_size:.1f}" font-weight="{fweight}"{fstyle} fill="{theme["text"]}">{rt}</text>'
                        )
            else:
                parts.append(
                    f'  <text x="{cx:.2f}" y="{cy:.2f}" text-anchor="middle" dy="0.35em"{rot_attr} '
                    f'font-family="{_font(theme)}" font-size="{font_size:.1f}" font-weight="{fweight}"{fstyle} fill="{theme["text"]}">{rendered_title}</text>'
                )

    if badge:
        bw_pill = max(24.0, len(badge) * 6.8 + 10.0)
        bh_pill = 16.0
        bx = w - pad - bw_pill - 4.0
        by = pad + 4.0 if variant != "header" else h - pad - bh_pill - 4.0
        parts.append(
            f'  <rect x="{bx:.2f}" y="{by:.2f}" width="{bw_pill:.2f}" height="{bh_pill:.2f}" '
            f'rx="8" fill="{theme["accent"]}" stroke="{theme["white"]}" stroke-width="1"/>'
        )
        parts.append(
            f'  <text x="{bx + bw_pill/2:.2f}" y="{by + bh_pill/2:.2f}" text-anchor="middle" dy="0.35em" '
            f'font-family="{_font(theme)}" font-size="9.5" font-weight="700" fill="{theme["white"]}">{esc(badge)}</text>'
        )

    ports = {
        "left": [pad / w, 0.5],
        "right": [(w - pad) / w, 0.5],
        "top": [0.5, pad / h],
        "bottom": [0.5, (h - pad) / h],
        "top_left": [0.25, pad / h],
        "top_right": [0.75, pad / h],
        "bottom_left": [0.25, (h - pad) / h],
        "bottom_right": [0.75, (h - pad) / h],
    }
    return _wrap_svg(w, h, "\n".join(parts)), ports


def gen_trapezoid_block(
    w: float, h: float, params: dict[str, Any], theme: dict[str, str]
) -> tuple[str, dict[str, list[float]]]:
    """Single directional trapezoid atom (Encoder/Decoder/LoRA A or B/Projection)."""
    direction = str(params.get("direction", "right")).lower()  # right, left, up, down
    taper = max(0.08, min(0.40, float(params.get("taper", 0.22))))
    title = str(params.get("title", "Encoder"))
    subtitle = str(params.get("subtitle", ""))
    fill = str(params.get("fill") or theme["primary_light"])
    stroke = str(params.get("stroke") or theme["primary"])
    accent_bar = bool(params.get("accent_bar", True))
    stroke_w = float(params.get("stroke_width", 1.6))
    font_size = float(params.get("font_size", 13.0))
    italic = bool(params.get("italic", False))
    math_sub = bool(params.get("math", False))
    gradient = bool(params.get("gradient", True))

    pad = 2.0
    x0, y0, x1, y1 = pad, pad, w - pad, h - pad
    dx = (x1 - x0) * taper
    dy = (y1 - y0) * taper

    if direction == "right":
        pts = [(x0, y0), (x1, y0 + dy), (x1, y1 - dy), (x0, y1)]
    elif direction == "left":
        pts = [(x0, y0 + dy), (x1, y0), (x1, y1), (x0, y1 - dy)]
    elif direction == "down":
        pts = [(x0, y0), (x1, y0), (x1 - dx, y1), (x0 + dx, y1)]
    else:
        pts = [(x0 + dx, y0), (x1 - dx, y0), (x1, y1), (x0, y1)]

    pts_str = " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)
    parts: list[str] = []
    if gradient and fill.startswith("#"):
        grad_id = "trap_grad"
        fill_top = lighten(fill, 0.25)
        parts.extend([
            "  <defs>",
            f'    <linearGradient id="{grad_id}" x1="0%" y1="0%" x2="0%" y2="100%">',
            f'      <stop offset="0%" stop-color="{fill_top}"/>',
            f'      <stop offset="100%" stop-color="{fill}"/>',
            "    </linearGradient>",
            "  </defs>",
            f'  <polygon points="{pts_str}" fill="url(#{grad_id})" stroke="{stroke}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>',
        ])
    else:
        parts.append(
            f'  <polygon points="{pts_str}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>'
        )

    if accent_bar and direction in ("right", "left"):
        bx = x0 if direction == "right" else x1 - 4.0
        parts.append(
            f'  <rect x="{bx:.2f}" y="{y0 + 3:.2f}" width="4.0" height="{max(4.0, h - 2*pad - 6):.2f}" rx="1.5" fill="{stroke}" opacity="0.85"/>'
        )

    cx, cy = w / 2.0, h / 2.0
    text_orient = str(params.get("text_orientation", params.get("orientation", "horizontal"))).lower()
    is_vert = text_orient in ("vertical", "vertical_down", "vertical_up")
    vert_angle = -90 if text_orient == "vertical_up" else 90
    rot_attr = f' transform="rotate({vert_angle} {cx:.2f} {cy:.2f})"' if is_vert else ""
    fstyle = ' font-style="italic"' if italic else ""
    rendered_title = _format_math(title, max(7.5, font_size * 0.72)) if math_sub else esc(title)
    if subtitle and not is_vert:
        parts.append(
            f'  <text x="{cx:.2f}" y="{cy - 8:.2f}" text-anchor="middle" dy="0.35em" '
            f'font-family="{_font(theme)}" font-size="{font_size:.1f}" font-weight="700"{fstyle} fill="{theme["text"]}">{rendered_title}</text>'
        )
        parts.append(
            f'  <text x="{cx:.2f}" y="{cy + 10:.2f}" text-anchor="middle" dy="0.35em" '
            f'font-family="{_font(theme)}" font-size="{max(9.5, font_size - 2.5):.1f}" fill="{theme["muted"]}">{esc(subtitle)}</text>'
        )
    elif title:
        lines = title.split("\n")
        if len(lines) > 1 and is_vert:
            step = font_size * 1.18
            start_x = cx - (len(lines) - 1) * step / 2.0
            for idx, ln in enumerate(lines):
                lx = start_x + idx * step
                rt = _format_math(ln, max(7.5, font_size * 0.72)) if math_sub else esc(ln)
                parts.append(
                    f'  <text x="{lx:.2f}" y="{cy:.2f}" text-anchor="middle" dy="0.35em" '
                    f'transform="rotate({vert_angle} {lx:.2f} {cy:.2f})" '
                    f'font-family="{_font(theme)}" font-size="{font_size:.1f}" font-weight="700"{fstyle} fill="{theme["text"]}">{rt}</text>'
                )
        else:
            parts.append(
                f'  <text x="{cx:.2f}" y="{cy:.2f}" text-anchor="middle" dy="0.35em"{rot_attr} '
                f'font-family="{_font(theme)}" font-size="{font_size:.1f}" font-weight="700"{fstyle} fill="{theme["text"]}">{rendered_title}</text>'
            )

    ports = {
        "left": [pad / w, 0.5],
        "right": [(w - pad) / w, 0.5],
        "top": [0.5, pad / h],
        "bottom": [0.5, (h - pad) / h],
    }
    return _wrap_svg(w, h, "\n".join(parts)), ports


def gen_cuboid_3d(
    w: float, h: float, params: dict[str, Any], theme: dict[str, str]
) -> tuple[str, dict[str, list[float]]]:
    """Single isometric 3D cuboid / feature slab / diagonal 3D bar atom.
    Supports orientation='vertical' (standing slab), 'horizontal' (lying bar), or 'diagonal' (45-deg receding bar)."""
    orientation = str(params.get("orientation", "vertical")).lower()
    base_color = str(params.get("color") or theme["primary_mid"])
    stroke = str(params.get("stroke") or darken(base_color, 0.45))
    stroke_w = float(params.get("stroke_width", 1.25))
    label = str(params.get("label", ""))

    pad = 2.0
    if orientation == "diagonal":
        face = float(params.get("face_size", min(max(10.0, min(w, h) * 0.24), 18.0)))
        front_w = face
        front_h = face
        depth_x = max(8.0, w - 2 * pad - front_w)
        depth_y = max(8.0, h - 2 * pad - front_h)
    elif orientation == "horizontal":
        depth_x = float(params.get("depth_x", min(max(8.0, w * 0.14), 16.0)))
        depth_y = float(params.get("depth_y", min(max(6.0, h * 0.28), 14.0)))
        front_w = max(12.0, w - 2 * pad - depth_x)
        front_h = max(6.0, h - 2 * pad - depth_y)
    else:
        depth_x = float(params.get("depth_x", min(max(7.0, w * 0.32), 18.0)))
        depth_y = float(params.get("depth_y", min(max(6.0, h * 0.14), 14.0)))
        front_w = max(6.0, w - 2 * pad - depth_x)
        front_h = max(12.0, h - 2 * pad - depth_y)

    x0 = pad
    y0 = pad + depth_y
    x1 = x0 + front_w
    y1 = y0 + front_h

    c_front = base_color
    c_top = lighten(c_front, 0.28)
    c_side = darken(c_front, 0.22)

    top_pts = f"{x0:.2f},{y0:.2f} {x0+depth_x:.2f},{y0-depth_y:.2f} {x1+depth_x:.2f},{y0-depth_y:.2f} {x1:.2f},{y0:.2f}"
    side_pts = f"{x1:.2f},{y0:.2f} {x1+depth_x:.2f},{y0-depth_y:.2f} {x1+depth_x:.2f},{y1-depth_y:.2f} {x1:.2f},{y1:.2f}"

    parts = [
        f'  <polygon points="{top_pts}" fill="{c_top}" stroke="{stroke}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>',
        f'  <polygon points="{side_pts}" fill="{c_side}" stroke="{stroke}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>',
        f'  <rect x="{x0:.2f}" y="{y0:.2f}" width="{front_w:.2f}" height="{front_h:.2f}" fill="{c_front}" stroke="{stroke}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>',
    ]
    if label:
        parts.append(
            f'  <text x="{x0 + front_w/2:.2f}" y="{y0 + front_h/2:.2f}" text-anchor="middle" dy="0.35em" '
            f'font-family="{_font(theme)}" font-size="10.5" font-weight="700" fill="{theme["text"]}">{esc(label)}</text>'
        )

    cy_norm = (y0 + front_h / 2.0) / h
    ports = {
        "left": [x0 / w, cy_norm],
        "right": [(x1 + depth_x) / w, (y0 - depth_y / 2.0 + front_h / 2.0) / h],
        "top": [(x0 + front_w / 2.0 + depth_x / 2.0) / w, pad / h],
        "bottom": [(x0 + front_w / 2.0) / w, y1 / h],
    }
    return _wrap_svg(w, h, "\n".join(parts)), ports


def gen_stacked_frame(
    w: float, h: float, params: dict[str, Any], theme: dict[str, str]
) -> tuple[str, dict[str, list[float]]]:
    """Layered repeating container frame (×N / N blocks)."""
    stacks = max(1, min(5, int(params.get("stacks", 3))))
    dx = float(params.get("offset_x", 5.0))
    dy = float(params.get("offset_y", 4.5))
    r = float(params.get("radius", 14.0))
    title = str(params.get("title", "Backbone Block"))
    count_label = str(params.get("count_label", "N blocks"))
    fill = str(params.get("fill") or theme["surface_alt"])
    stroke = str(params.get("stroke") or theme["stroke"])

    pad = 2.0
    total_dx = dx * (stacks - 1)
    total_dy = dy * (stacks - 1)
    fw = max(24.0, w - 2 * pad - total_dx)
    fh = max(24.0, h - 2 * pad - total_dy)

    parts: list[str] = []
    for i in range(stacks - 1, -1, -1):
        sx = pad + i * dx
        sy = pad + (stacks - 1 - i) * dy
        dash = ' stroke-dasharray="4 2.5"' if i > 0 else ""
        sheet_fill = lighten(fill, 0.22 * i) if (i > 0 and fill.startswith("#")) else fill
        sw = 1.1 if i > 0 else 1.5
        parts.append(
            f'  <rect x="{sx:.2f}" y="{sy:.2f}" width="{fw:.2f}" height="{fh:.2f}" '
            f'rx="{r:.2f}" fill="{sheet_fill}" stroke="{stroke}" stroke-width="{sw:.2f}"{dash}/>'
        )

    front_x = pad
    front_y = pad + total_dy
    if title:
        tx = front_x + (fw * 0.40 if count_label else fw * 0.50)
        parts.append(
            f'  <text x="{tx:.2f}" y="{front_y + 18:.2f}" text-anchor="middle" dy="0.35em" '
            f'font-family="{_font(theme)}" font-size="13.5" font-weight="700" fill="{theme["text"]}">{esc(title)}</text>'
        )
    if count_label:
        parts.append(
            f'  <text x="{front_x + fw - 12:.2f}" y="{front_y + 18:.2f}" text-anchor="end" dy="0.35em" '
            f'font-family="{_font(theme)}" font-size="12.5" font-style="italic" fill="{theme["text"]}">{esc(count_label)}</text>'
        )

    ports = {
        "left": [front_x / w, (front_y + fh / 2.0) / h],
        "right": [(front_x + fw) / w, (front_y + fh / 2.0) / h],
        "top": [(front_x + fw / 2.0) / w, front_y / h],
        "bottom": [(front_x + fw / 2.0) / w, (front_y + fh) / h],
    }
    return _wrap_svg(w, h, "\n".join(parts)), ports


def gen_matrix_grid(
    w: float, h: float, params: dict[str, Any], theme: dict[str, str]
) -> tuple[str, dict[str, list[float]]]:
    """Unified 2D cell grid atom: covers ViT patch grids (spaced) AND labeled heatmaps/matrices (joined)."""
    rows = max(2, min(12, int(params.get("rows", 4))))
    cols = max(2, min(12, int(params.get("cols", 4))))
    gap = float(params.get("gap", 0.0))  # 0.0 = joined matrix; 2.5 = patch grid
    cell_radius = float(params.get("cell_radius", 2.5 if gap > 0 else 0.0))
    row_labels = list(params.get("row_labels") or [])
    col_labels = list(params.get("col_labels") or [])
    title = str(params.get("title", ""))
    low_color = str(params.get("low_color") or theme["primary_light"])
    high_color = str(params.get("high_color") or theme["accent"])
    stroke = str(params.get("stroke") or (theme["primary"] if gap > 0 else theme["stroke"]))
    values = params.get("values")
    highlight_cells = params.get("highlight_cells") or []
    hi_set = {(int(rc[0]), int(rc[1])) for rc in highlight_cells if len(rc) == 2}

    left_m = 18.0 if row_labels else 4.0
    top_m = 16.0 if col_labels else 4.0
    bot_m = 18.0 if title else 4.0
    right_m = 4.0

    avail_w = max(16.0, w - left_m - right_m)
    avail_h = max(16.0, h - top_m - bot_m)

    if gap > 0:
        side = min((avail_w - gap * (cols - 1)) / cols, (avail_h - gap * (rows - 1)) / rows)
        cw = ch = side
        gw = cols * side + (cols - 1) * gap
        gh = rows * side + (rows - 1) * gap
        ox = left_m + (avail_w - gw) / 2.0
        oy = top_m + (avail_h - gh) / 2.0
    else:
        cw = avail_w / cols
        ch = avail_h / rows
        gw, gh = avail_w, avail_h
        ox, oy = left_m, top_m

    parts: list[str] = []
    for c in range(cols):
        if c < len(col_labels):
            cx = ox + c * (cw + gap) + cw / 2.0
            parts.append(
                f'  <text x="{cx:.2f}" y="{oy - 6:.2f}" text-anchor="middle" dy="0.35em" '
                f'font-family="{_font(theme)}" font-size="8.5" fill="{theme["text"]}">{_format_math(str(col_labels[c]), 6.8, 2.2)}</text>'
            )
    for r in range(rows):
        if r < len(row_labels):
            ry = oy + r * (ch + gap) + ch / 2.0
            parts.append(
                f'  <text x="{ox - 4:.2f}" y="{ry:.2f}" text-anchor="end" dy="0.35em" '
                f'font-family="{_font(theme)}" font-size="8.5" fill="{theme["text"]}">{_format_math(str(row_labels[r]), 6.8, 2.2)}</text>'
            )

    for r in range(rows):
        for c in range(cols):
            x0 = ox + c * (cw + gap)
            y0 = oy + r * (ch + gap)
            if values and r < len(values) and c < len(values[r]):
                val = max(0.0, min(1.0, float(values[r][c])))
                fill = mix_hex(low_color, high_color, val)
                cst = stroke
            elif (r, c) in hi_set:
                fill = high_color
                cst = darken(high_color, 0.25)
            else:
                fill = mix_hex(low_color, theme["white"], 0.22 if (gap > 0 and (r + c) % 2 == 0) else 0.0)
                cst = stroke
            rx_attr = f' rx="{cell_radius:.1f}"' if cell_radius > 0 else ""
            sw = 1.15 if gap > 0 else 0.9
            parts.append(
                f'  <rect x="{x0:.2f}" y="{y0:.2f}" width="{cw:.2f}" height="{ch:.2f}"{rx_attr} '
                f'fill="{fill}" stroke="{cst}" stroke-width="{sw:.2f}"/>'
            )

    if title:
        title_size = float(params.get("title_size", 10.4))
        parts.append(
            f'  <text x="{w/2:.2f}" y="{h - bot_m * 0.44:.2f}" text-anchor="middle" dy="0.35em" '
            f'font-family="{_font(theme)}" font-size="{title_size:.1f}" font-weight="600" fill="{theme["text"]}">{esc(title)}</text>'
        )

    mid_y = (oy + gh / 2.0) / h
    mid_x = (ox + gw / 2.0) / w
    ports = {
        "left": [ox / w, mid_y],
        "right": [(ox + gw) / w, mid_y],
        "top": [mid_x, oy / h],
        "bottom": [mid_x, (h - 2.0) / h if title else (oy + gh) / h],
    }
    return _wrap_svg(w, h, "\n".join(parts)), ports


def gen_loss_badge(
    w: float, h: float, params: dict[str, Any], theme: dict[str, str]
) -> tuple[str, dict[str, list[float]]]:
    """Single supervision / loss objective node (pill or hexagon)."""
    symbol = str(params.get("symbol", "L_total"))
    subtitle = str(params.get("subtitle", ""))
    shape = str(params.get("shape", "pill")).lower()
    fill = str(params.get("fill") or theme["accent_light"])
    stroke = str(params.get("stroke") or theme["accent"])
    dashed = bool(params.get("dashed", False))
    dash_attr = ' stroke-dasharray="5 3"' if dashed else ""

    pad = 2.0
    bw, bh = w - 2 * pad, h - 2 * pad
    parts: list[str] = []

    if shape == "hexagon":
        cut = min(14.0, bw * 0.18)
        pts = [
            (pad + cut, pad),
            (w - pad - cut, pad),
            (w - pad, h / 2.0),
            (w - pad - cut, h - pad),
            (pad + cut, h - pad),
            (pad, h / 2.0),
        ]
        pts_str = " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)
        parts.append(
            f'  <polygon points="{pts_str}" fill="{fill}" stroke="{stroke}" stroke-width="1.8"{dash_attr} stroke-linejoin="round"/>'
        )
    else:
        parts.append(
            f'  <rect x="{pad:.2f}" y="{pad:.2f}" width="{bw:.2f}" height="{bh:.2f}" '
            f'rx="{bh/2.0:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="1.8"{dash_attr}/>'
        )

    cx, cy = w / 2.0, h / 2.0
    orient = str(params.get("orientation", "horizontal")).lower()
    is_vert = orient in ("vertical", "vertical_down", "vertical_up")
    vert_angle = -90 if orient == "vertical_up" else 90
    rot_attr = f' transform="rotate({vert_angle} {cx:.2f} {cy:.2f})"' if is_vert else ""
    if subtitle and not is_vert:
        parts.append(
            f'  <text x="{cx:.2f}" y="{cy - 6.5:.2f}" text-anchor="middle" dy="0.35em" '
            f'font-family="{_font(theme)}" font-size="13.0" font-weight="700" font-style="italic" fill="{darken(stroke, 0.35)}">{_format_math(symbol, 9.5, 3.5)}</text>'
        )
        parts.append(
            f'  <text x="{cx:.2f}" y="{cy + 9.0:.2f}" text-anchor="middle" dy="0.35em" '
            f'font-family="{_font(theme)}" font-size="9.5" fill="{theme["muted"]}">{esc(subtitle)}</text>'
        )
    else:
        parts.append(
            f'  <text x="{cx:.2f}" y="{cy:.2f}" text-anchor="middle" dy="0.35em"{rot_attr} '
            f'font-family="{_font(theme)}" font-size="13.5" font-weight="700" font-style="italic" fill="{darken(stroke, 0.35)}">{_format_math(symbol, 9.5, 3.5)}</text>'
        )

    ports = {
        "left": [pad / w, 0.5],
        "right": [(w - pad) / w, 0.5],
        "top": [0.5, pad / h],
        "bottom": [0.5, (h - pad) / h],
    }
    return _wrap_svg(w, h, "\n".join(parts)), ports


def gen_data_slot(
    w: float, h: float, params: dict[str, Any], theme: dict[str, str]
) -> tuple[str, dict[str, list[float]]]:
    """Single standardized container slot for real RGB images, masks, or plots.
    Supports `border: false` (for borderless transparent 3D renders) and `clip_shape: 'rect' | 'oval'`."""
    label = str(params.get("label", "Input Image"))
    sublabel = str(params.get("sublabel", "H x W x 3"))
    slot_type = str(params.get("slot_type", "image")).lower()
    image_path = params.get("imagePath")
    show_border = bool(params.get("border", True))
    clip_shape = str(params.get("clip_shape", "rect")).lower()  # rect or oval
    radius = float(params.get("radius", 6.0))
    stroke = str(params.get("stroke") or theme["border"])
    fill = str(params.get("fill") or theme["surface"])

    pad = 0.0 if (image_path and not show_border) else 2.0
    bw, bh = max(2.0, w - 2 * pad), max(2.0, h - 2 * pad)
    parts: list[str] = []

    if image_path and Path(str(image_path)).exists():
        img_p = Path(str(image_path))
        mime, _ = mimetypes.guess_type(str(img_p))
        mime = mime or "image/png"
        b64 = base64.b64encode(img_p.read_bytes()).decode("ascii")
        clip_id = "slot_clip"
        if clip_shape == "oval":
            clip_geom = f'<ellipse cx="{w/2:.2f}" cy="{h/2:.2f}" rx="{bw/2:.2f}" ry="{bh/2:.2f}"/>'
            border_geom = f'  <ellipse cx="{w/2:.2f}" cy="{h/2:.2f}" rx="{bw/2:.2f}" ry="{bh/2:.2f}" fill="none" stroke="{theme["stroke"]}" stroke-width="1.5"/>'
        else:
            clip_geom = f'<rect x="{pad:.2f}" y="{pad:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="{radius:.2f}"/>'
            border_geom = f'  <rect x="{pad:.2f}" y="{pad:.2f}" width="{bw:.2f}" height="{bh:.2f}" rx="{radius:.2f}" fill="none" stroke="{theme["stroke"]}" stroke-width="1.5"/>'
        parts.extend([
            "  <defs>",
            f'    <clipPath id="{clip_id}">{clip_geom}</clipPath>',
            "  </defs>",
            f'  <image href="data:{mime};base64,{b64}" x="{pad:.2f}" y="{pad:.2f}" width="{bw:.2f}" height="{bh:.2f}" preserveAspectRatio="xMidYMid slice" clip-path="url(#{clip_id})"/>',
        ])
        if show_border and stroke.lower() != "none":
            parts.append(border_geom)
    else:
        if clip_shape == "oval":
            parts.append(
                f'  <ellipse cx="{w/2:.2f}" cy="{h/2:.2f}" rx="{bw/2:.2f}" ry="{bh/2:.2f}" '
                f'fill="{fill}" stroke="{stroke}" stroke-width="1.5" stroke-dasharray="5 3"/>'
            )
        else:
            parts.append(
                f'  <rect x="{pad:.2f}" y="{pad:.2f}" width="{bw:.2f}" height="{bh:.2f}" '
                f'rx="{radius:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="1.5" stroke-dasharray="5 3"/>'
            )
        cx, cy = w / 2.0, h / 2.0 - 10.0
        if slot_type == "plot":
            ax0, ay0 = cx - 18, cy + 12
            parts.extend([
                f'  <polyline points="{ax0:.1f},{cy-12:.1f} {ax0:.1f},{ay0:.1f} {cx+20:.1f},{ay0:.1f}" fill="none" stroke="{theme["muted"]}" stroke-width="1.6" stroke-linecap="round"/>',
                f'  <polyline points="{ax0+3:.1f},{ay0-4:.1f} {ax0+12:.1f},{ay0-14:.1f} {ax0+22:.1f},{ay0-9:.1f} {ax0+33:.1f},{ay0-22:.1f}" fill="none" stroke="{theme["primary"]}" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"/>',
            ])
        else:
            parts.extend([
                f'  <rect x="{cx-18:.1f}" y="{cy-12:.1f}" width="36" height="24" rx="3" fill="none" stroke="{theme["muted"]}" stroke-width="1.5"/>',
                f'  <circle cx="{cx-9:.1f}" cy="{cy-4:.1f}" r="3" fill="{theme["accent"]}"/>',
                f'  <polyline points="{cx-16:.1f},{cy+10:.1f} {cx-5:.1f},{cy:.1f} {cx+3:.1f},{cy+6:.1f} {cx+10:.1f},{cy-2:.1f} {cx+16:.1f},{cy+10:.1f}" fill="none" stroke="{theme["primary"]}" stroke-width="1.5" stroke-linejoin="round"/>',
            ])
        parts.append(
            f'  <text x="{w/2:.2f}" y="{h/2 + 14:.2f}" text-anchor="middle" dy="0.35em" '
            f'font-family="{_font(theme)}" font-size="11.0" font-weight="600" fill="{theme["text"]}">{esc(label)}</text>'
        )
        if sublabel:
            parts.append(
                f'  <text x="{w/2:.2f}" y="{h/2 + 27:.2f}" text-anchor="middle" dy="0.35em" '
                f'font-family="{_font(theme)}" font-size="9.5" fill="{theme["muted"]}">{esc(sublabel)}</text>'
            )

    ports = {
        "left": [pad / w, 0.5],
        "right": [(w - pad) / w, 0.5],
        "top": [0.5, pad / h],
        "bottom": [0.5, (h - pad) / h],
    }
    return _wrap_svg(w, h, "\n".join(parts)), ports


def gen_op_circle_badge(
    w: float, h: float, params: dict[str, Any], theme: dict[str, str]
) -> tuple[str, dict[str, list[float]]]:
    """Generic circular operator / symbol badge (e.g. C, M, S, σ, L_u, L_s)."""
    symbol = str(params.get("symbol", "C"))
    fill = str(params.get("fill") or theme["surface"])
    stroke = str(params.get("stroke") or theme["stroke"])
    text_color = str(params.get("color") or theme["text"])
    italic = bool(params.get("italic", False))
    math_sub = bool(params.get("math", True))
    font_size = float(params.get("font_size", min(w, h) * 0.44))

    r = min(w, h) / 2.0 - 2.0
    cx, cy = w / 2.0, h / 2.0
    fstyle = ' font-style="italic"' if italic else ""
    rendered = _format_math(symbol, max(7.0, font_size * 0.68), 2.8) if math_sub else esc(symbol)
    parts = [
        f'  <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>',
        f'  <text x="{cx:.2f}" y="{cy:.2f}" text-anchor="middle" dy="0.35em" '
        f'font-family="{_font(theme)}" font-size="{font_size:.1f}" font-weight="700"{fstyle} fill="{text_color}">{rendered}</text>',
    ]
    ports = {
        "left": [(cx - r) / w, 0.5],
        "right": [(cx + r) / w, 0.5],
        "top": [0.5, (cy - r) / h],
        "bottom": [0.5, (cy + r) / h],
    }
    return _wrap_svg(w, h, "\n".join(parts)), ports


def gen_bev_plane(
    w: float, h: float, params: dict[str, Any], theme: dict[str, str]
) -> tuple[str, dict[str, list[float]]]:
    """Single isometric horizontal BEV / perspective feature plane or thin 3D slab."""
    base_color = str(params.get("color") or theme["primary_mid"])
    stroke = str(params.get("stroke") or darken(base_color, 0.42))
    skew = float(params.get("skew", min(26.0, w * 0.24)))
    thickness = float(params.get("thickness", min(11.0, h * 0.26)))  # 0 = flat sheet; >0 = thin 3D slab
    label = str(params.get("label", ""))
    stroke_w = float(params.get("stroke_width", 1.25))

    pad = 2.0
    x0, x1 = pad, w - pad
    y_top = pad
    y_mid = h - pad - thickness
    y_bot = h - pad

    # Parallelogram top face
    tl = (x0 + skew, y_top)
    tr = (x1, y_top)
    br = (x1 - skew, y_mid)
    bl = (x0, y_mid)

    c_top = lighten(base_color, 0.22)
    c_front = base_color
    c_side = darken(base_color, 0.22)

    parts: list[str] = []
    if thickness > 0.5:
        front_pts = f"{bl[0]:.2f},{bl[1]:.2f} {br[0]:.2f},{br[1]:.2f} {br[0]:.2f},{y_bot:.2f} {bl[0]:.2f},{y_bot:.2f}"
        side_pts = f"{br[0]:.2f},{br[1]:.2f} {tr[0]:.2f},{tr[1]:.2f} {tr[0]:.2f},{tr[1]+thickness:.2f} {br[0]:.2f},{y_bot:.2f}"
        parts.append(f'  <polygon points="{front_pts}" fill="{c_front}" stroke="{stroke}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>')
        parts.append(f'  <polygon points="{side_pts}" fill="{c_side}" stroke="{stroke}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>')

    top_pts = f"{tl[0]:.2f},{tl[1]:.2f} {tr[0]:.2f},{tr[1]:.2f} {br[0]:.2f},{br[1]:.2f} {bl[0]:.2f},{bl[1]:.2f}"
    parts.append(f'  <polygon points="{top_pts}" fill="{c_top}" stroke="{stroke}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>')

    if label:
        cx = (tl[0] + br[0]) / 2.0
        cy = (y_top + y_mid) / 2.0
        parts.append(
            f'  <text x="{cx:.2f}" y="{cy:.2f}" text-anchor="middle" dy="0.35em" '
            f'font-family="{_font(theme)}" font-size="11.0" font-weight="700" fill="{theme["text"]}">{esc(label)}</text>'
        )

    ports = {
        "left": [(x0 + skew * 0.5) / w, (y_top + y_mid) / (2.0 * h)],
        "right": [(x1 - skew * 0.5) / w, (y_top + y_mid) / (2.0 * h)],
        "top": [0.5, y_top / h],
        "bottom": [0.5, y_bot / h],
    }
    return _wrap_svg(w, h, "\n".join(parts)), ports


def gen_voxel_cube(
    w: float, h: float, params: dict[str, Any], theme: dict[str, str]
) -> tuple[str, dict[str, list[float]]]:
    """Single isometric 3D subdivided voxel volume grid cube (for 3D detection / voxelization)."""
    subdiv = max(1, min(4, int(params.get("subdiv", 3))))
    base_color = str(params.get("color") or theme["primary_light"])
    stroke = str(params.get("stroke") or theme["primary"])
    show_points = bool(params.get("show_points", False))
    highlight_cell = bool(params.get("highlight_cell", True))

    pad = 4.0
    dx = (w - 2 * pad) * 0.28
    dy = (h - 2 * pad) * 0.24
    fw = max(16.0, w - 2 * pad - dx)
    fh = max(16.0, h - 2 * pad - dy)
    x0, y0 = pad, pad + dy
    x1, y1 = x0 + fw, y0 + fh

    c_front = base_color
    c_top = lighten(base_color, 0.32)
    c_side = darken(base_color, 0.14)

    top_pts = f"{x0:.2f},{y0:.2f} {x0+dx:.2f},{y0-dy:.2f} {x1+dx:.2f},{y0-dy:.2f} {x1:.2f},{y0:.2f}"
    side_pts = f"{x1:.2f},{y0:.2f} {x1+dx:.2f},{y0-dy:.2f} {x1+dx:.2f},{y1-dy:.2f} {x1:.2f},{y1:.2f}"

    parts = [
        f'  <polygon points="{top_pts}" fill="{c_top}" fill-opacity="0.88" stroke="{stroke}" stroke-width="1.35" stroke-linejoin="round"/>',
        f'  <polygon points="{side_pts}" fill="{c_side}" fill-opacity="0.88" stroke="{stroke}" stroke-width="1.35" stroke-linejoin="round"/>',
        f'  <rect x="{x0:.2f}" y="{y0:.2f}" width="{fw:.2f}" height="{fh:.2f}" fill="{c_front}" fill-opacity="0.85" stroke="{stroke}" stroke-width="1.35" stroke-linejoin="round"/>',
    ]

    # Subdivision grid lines on front, top, and side faces
    for i in range(1, subdiv):
        t = i / subdiv
        # Front vertical & horizontal
        parts.append(f'  <line x1="{x0 + fw*t:.2f}" y1="{y0:.2f}" x2="{x0 + fw*t:.2f}" y2="{y1:.2f}" stroke="{stroke}" stroke-width="0.75" opacity="0.65"/>')
        parts.append(f'  <line x1="{x0:.2f}" y1="{y0 + fh*t:.2f}" x2="{x1:.2f}" y2="{y0 + fh*t:.2f}" stroke="{stroke}" stroke-width="0.75" opacity="0.65"/>')
        # Top face grid
        parts.append(f'  <line x1="{x0 + fw*t:.2f}" y1="{y0:.2f}" x2="{x0 + fw*t + dx:.2f}" y2="{y0 - dy:.2f}" stroke="{stroke}" stroke-width="0.75" opacity="0.65"/>')
        parts.append(f'  <line x1="{x0 + dx*t:.2f}" y1="{y0 - dy*t:.2f}" x2="{x1 + dx*t:.2f}" y2="{y0 - dy*t:.2f}" stroke="{stroke}" stroke-width="0.75" opacity="0.65"/>')
        # Side face grid
        parts.append(f'  <line x1="{x1:.2f}" y1="{y0 + fh*t:.2f}" x2="{x1 + dx:.2f}" y2="{y0 + fh*t - dy:.2f}" stroke="{stroke}" stroke-width="0.75" opacity="0.65"/>')
        parts.append(f'  <line x1="{x1 + dx*t:.2f}" y1="{y0 - dy*t:.2f}" x2="{x1 + dx*t:.2f}" y2="{y1 - dy*t:.2f}" stroke="{stroke}" stroke-width="0.75" opacity="0.65"/>')

    if highlight_cell and subdiv >= 2:
        cw, ch = fw / subdiv, fh / subdiv
        hx, hy = x0 + cw * (subdiv // 2), y0 + ch * (subdiv // 2)
        parts.append(
            f'  <rect x="{hx:.2f}" y="{hy:.2f}" width="{cw:.2f}" height="{ch:.2f}" '
            f'fill="{theme["accent"]}" fill-opacity="0.55" stroke="{darken(theme["accent"], 0.2)}" stroke-width="1.2"/>'
        )

    if show_points:
        pts = [(0.3, 0.35), (0.65, 0.28), (0.45, 0.68), (0.72, 0.72)]
        for u, v in pts:
            parts.append(f'  <circle cx="{x0 + fw*u:.2f}" cy="{y0 + fh*v:.2f}" r="2.2" fill="{theme["accent"]}"/>')

    ports = {
        "left": [x0 / w, (y0 + fh / 2.0) / h],
        "right": [(x1 + dx) / w, (y0 - dy / 2.0 + fh / 2.0) / h],
        "top": [(x0 + fw / 2.0 + dx / 2.0) / w, pad / h],
        "bottom": [(x0 + fw / 2.0) / w, y1 / h],
    }
    return _wrap_svg(w, h, "\n".join(parts)), ports


def gen_polar_grid(
    w: float, h: float, params: dict[str, Any], theme: dict[str, str]
) -> tuple[str, dict[str, list[float]]]:
    """Concentric polar / BEV radar grid with radial sectors and optional query points."""
    rings = max(2, min(6, int(params.get("rings", 4))))
    sectors = max(4, min(16, int(params.get("sectors", 8))))
    show_queries = bool(params.get("show_queries", True))
    stroke = str(params.get("stroke") or theme["stroke"])
    accent = str(params.get("accent") or theme["accent"])

    cx, cy = w / 2.0, h / 2.0
    max_r = min(w, h) / 2.0 - 4.0
    parts = [f'  <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{max_r:.2f}" fill="{theme["surface"]}" stroke="{stroke}" stroke-width="1.6"/>']

    for i in range(1, rings):
        rr = max_r * i / rings
        parts.append(f'  <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{rr:.2f}" fill="none" stroke="{stroke}" stroke-width="1.1" opacity="0.75"/>')

    for s in range(sectors):
        ang = 2.0 * math.pi * s / sectors
        x2 = cx + max_r * math.cos(ang)
        y2 = cy + max_r * math.sin(ang)
        parts.append(f'  <line x1="{cx:.2f}" y1="{cy:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}" stroke-width="1.0" opacity="0.65"/>')

    if show_queries:
        # Highlight one radial ray + query dots (classic RaCFormer/BEV polar query motif)
        q_angles = [0.0, math.pi / 4.0, -math.pi / 4.0]
        parts.append(f'  <line x1="{cx:.2f}" y1="{cy:.2f}" x2="{cx + max_r:.2f}" y2="{cy:.2f}" stroke="{accent}" stroke-width="1.6"/>')
        for ri in range(1, rings + 1):
            rr = max_r * ri / rings
            parts.append(f'  <circle cx="{cx + rr:.2f}" cy="{cy:.2f}" r="3.0" fill="{accent}" stroke="{theme["white"]}" stroke-width="0.8"/>')
        for ang in q_angles[1:]:
            rr = max_r * (rings - 1) / rings
            parts.append(f'  <circle cx="{cx + rr*math.cos(ang):.2f}" cy="{cy + rr*math.sin(ang):.2f}" r="2.8" fill="{theme["primary"]}" stroke="{theme["white"]}" stroke-width="0.8"/>')

    ports = {
        "left": [(cx - max_r) / w, 0.5],
        "right": [(cx + max_r) / w, 0.5],
        "top": [0.5, (cy - max_r) / h],
        "bottom": [0.5, (cy + max_r) / h],
    }
    return _wrap_svg(w, h, "\n".join(parts)), ports


def gen_distribution_curve(
    w: float, h: float, params: dict[str, Any], theme: dict[str, str]
) -> tuple[str, dict[str, list[float]]]:
    """Inline Gaussian / bimodal probability density curve (for uncertainty, JSD, conformal calibration)."""
    mode = str(params.get("mode", "bimodal")).lower()  # unimodal, bimodal, dual_overlap
    c1 = str(params.get("color_1") or theme["primary"])
    c2 = str(params.get("color_2") or theme["accent"])
    label = str(params.get("label", ""))
    show_axis = bool(params.get("show_axis", True))

    pad_x = 6.0
    pad_top = 6.0
    pad_bot = 16.0 if label else 6.0
    gw = max(20.0, w - 2 * pad_x)
    gh = max(16.0, h - pad_top - pad_bot)
    base_y = pad_top + gh

    def _curve_path(mu: float, sigma: float, amp: float = 0.92) -> tuple[str, str]:
        pts = []
        steps = 28
        for i in range(steps + 1):
            u = i / steps
            x = pad_x + u * gw
            val = amp * math.exp(-0.5 * ((u - mu) / sigma) ** 2)
            y = base_y - val * gh
            pts.append((x, y))
        line_d = "M " + " L ".join(f"{px:.2f} {py:.2f}" for px, py in pts)
        fill_d = line_d + f" L {pts[-1][0]:.2f} {base_y:.2f} L {pts[0][0]:.2f} {base_y:.2f} Z"
        return line_d, fill_d

    parts: list[str] = []
    if mode == "unimodal":
        ld, fd = _curve_path(0.5, 0.16, 0.92)
        parts.append(f'  <path d="{fd}" fill="{lighten(c1, 0.55)}" fill-opacity="0.55"/>')
        parts.append(f'  <path d="{ld}" fill="none" stroke="{c1}" stroke-width="2.0" stroke-linecap="round"/>')
    elif mode == "dual_overlap":
        ld1, fd1 = _curve_path(0.38, 0.16, 0.9)
        ld2, fd2 = _curve_path(0.62, 0.16, 0.82)
        parts.append(f'  <path d="{fd1}" fill="{lighten(c1, 0.5)}" fill-opacity="0.45"/>')
        parts.append(f'  <path d="{fd2}" fill="{lighten(c2, 0.5)}" fill-opacity="0.45"/>')
        parts.append(f'  <path d="{ld1}" fill="none" stroke="{c1}" stroke-width="2.0"/>')
        parts.append(f'  <path d="{ld2}" fill="none" stroke="{c2}" stroke-width="2.0"/>')
    else:  # bimodal
        pts = []
        steps = 36
        for i in range(steps + 1):
            u = i / steps
            x = pad_x + u * gw
            v = 0.92 * math.exp(-0.5 * ((u - 0.30) / 0.11) ** 2) + 0.72 * math.exp(-0.5 * ((u - 0.72) / 0.12) ** 2)
            y = base_y - min(0.98, v) * gh
            pts.append((x, y))
        ld = "M " + " L ".join(f"{px:.2f} {py:.2f}" for px, py in pts)
        fd = ld + f" L {pts[-1][0]:.2f} {base_y:.2f} L {pts[0][0]:.2f} {base_y:.2f} Z"
        parts.append(f'  <path d="{fd}" fill="{lighten(c2, 0.55)}" fill-opacity="0.45"/>')
        parts.append(f'  <path d="{ld}" fill="none" stroke="{c2}" stroke-width="2.0" stroke-linecap="round"/>')

    if show_axis:
        parts.append(f'  <line x1="{pad_x - 2:.2f}" y1="{base_y:.2f}" x2="{w - pad_x + 2:.2f}" y2="{base_y:.2f}" stroke="{theme["stroke"]}" stroke-width="1.2"/>')

    if label:
        parts.append(
            f'  <text x="{w/2:.2f}" y="{h - 7:.2f}" text-anchor="middle" dy="0.35em" '
            f'font-family="{_font(theme)}" font-size="10.0" font-weight="600" fill="{theme["text"]}">{esc(label)}</text>'
        )

    ports = {
        "left": [pad_x / w, (pad_top + gh / 2.0) / h],
        "right": [(w - pad_x) / w, (pad_top + gh / 2.0) / h],
        "top": [0.5, pad_top / h],
        "bottom": [0.5, base_y / h],
    }
    return _wrap_svg(w, h, "\n".join(parts)), ports


def gen_colorbar_scale(
    w: float, h: float, params: dict[str, Any], theme: dict[str, str]
) -> tuple[str, dict[str, list[float]]]:
    """Vertical or horizontal heatmap colorbar scale (e.g. 0.0 .. 1.0)."""
    orientation = str(params.get("orientation", "vertical")).lower()
    low_color = str(params.get("low_color") or "#0F172A")
    mid_color = str(params.get("mid_color") or theme["accent"])
    high_color = str(params.get("high_color") or "#FEF08A")
    min_lbl = str(params.get("min_label", "0.0"))
    max_lbl = str(params.get("max_label", "1.0"))

    grad_id = "cb_grad"
    parts: list[str] = ["  <defs>"]
    if orientation == "horizontal":
        parts.extend([
            f'    <linearGradient id="{grad_id}" x1="0%" y1="0%" x2="100%" y2="0%">',
            f'      <stop offset="0%" stop-color="{low_color}"/>',
            f'      <stop offset="50%" stop-color="{mid_color}"/>',
            f'      <stop offset="100%" stop-color="{high_color}"/>',
            "    </linearGradient>",
            "  </defs>",
            f'  <rect x="4" y="4" width="{w - 8:.2f}" height="{max(8.0, h - 22):.2f}" rx="2" fill="url(#{grad_id})" stroke="{theme["stroke"]}" stroke-width="1.0"/>',
            f'  <text x="4" y="{h - 7:.2f}" text-anchor="start" dy="0.35em" font-family="{_font(theme)}" font-size="9.0" fill="{theme["text"]}">{esc(min_lbl)}</text>',
            f'  <text x="{w - 4:.2f}" y="{h - 7:.2f}" text-anchor="end" dy="0.35em" font-family="{_font(theme)}" font-size="9.0" fill="{theme["text"]}">{esc(max_lbl)}</text>',
        ])
    else:
        bar_w = min(14.0, max(8.0, w * 0.36))
        parts.extend([
            f'    <linearGradient id="{grad_id}" x1="0%" y1="100%" x2="0%" y2="0%">',
            f'      <stop offset="0%" stop-color="{low_color}"/>',
            f'      <stop offset="50%" stop-color="{mid_color}"/>',
            f'      <stop offset="100%" stop-color="{high_color}"/>',
            "    </linearGradient>",
            "  </defs>",
            f'  <rect x="4" y="6" width="{bar_w:.2f}" height="{max(16.0, h - 12):.2f}" rx="2" fill="url(#{grad_id})" stroke="{theme["stroke"]}" stroke-width="1.0"/>',
            f'  <text x="{bar_w + 8:.2f}" y="10" text-anchor="start" dy="0.35em" font-family="{_font(theme)}" font-size="9.0" fill="{theme["text"]}">{esc(max_lbl)}</text>',
            f'  <text x="{bar_w + 8:.2f}" y="{h - 10:.2f}" text-anchor="start" dy="0.35em" font-family="{_font(theme)}" font-size="9.0" fill="{theme["text"]}">{esc(min_lbl)}</text>',
        ])

    ports = {"left": [0.05, 0.5], "right": [0.95, 0.5], "top": [0.5, 0.05], "bottom": [0.5, 0.95]}
    return _wrap_svg(w, h, "\n".join(parts)), ports


def gen_curly_brace(
    w: float, h: float, params: dict[str, Any], theme: dict[str, str]
) -> tuple[str, dict[str, list[float]]]:
    """Clean curly brace bracket pointing left, right, up, or down (for grouping / feature split)."""
    direction = str(params.get("direction", "down")).lower()  # down, up, left, right
    stroke = str(params.get("stroke") or theme["stroke"])
    sw = float(params.get("stroke_width", 1.8))

    p = 3.0
    if direction == "down":
        mx, y0, ym, y1 = w / 2.0, p, h * 0.48, h - p
        d = f"M {p:.2f} {y0:.2f} Q {p:.2f} {ym:.2f} {p + 10:.2f} {ym:.2f} L {mx - 8:.2f} {ym:.2f} Q {mx:.2f} {ym:.2f} {mx:.2f} {y1:.2f} Q {mx:.2f} {ym:.2f} {mx + 8:.2f} {ym:.2f} L {w - p - 10:.2f} {ym:.2f} Q {w - p:.2f} {ym:.2f} {w - p:.2f} {y0:.2f}"
    elif direction == "up":
        mx, y0, ym, y1 = w / 2.0, h - p, h * 0.52, p
        d = f"M {p:.2f} {y0:.2f} Q {p:.2f} {ym:.2f} {p + 10:.2f} {ym:.2f} L {mx - 8:.2f} {ym:.2f} Q {mx:.2f} {ym:.2f} {mx:.2f} {y1:.2f} Q {mx:.2f} {ym:.2f} {mx + 8:.2f} {ym:.2f} L {w - p - 10:.2f} {ym:.2f} Q {w - p:.2f} {ym:.2f} {w - p:.2f} {y0:.2f}"
    elif direction == "left":
        my, x0, xm, x1 = h / 2.0, w - p, w * 0.52, p
        d = f"M {x0:.2f} {p:.2f} Q {xm:.2f} {p:.2f} {xm:.2f} {p + 8:.2f} L {xm:.2f} {my - 6:.2f} Q {xm:.2f} {my:.2f} {x1:.2f} {my:.2f} Q {xm:.2f} {my:.2f} {xm:.2f} {my + 6:.2f} L {xm:.2f} {h - p - 8:.2f} Q {xm:.2f} {h - p:.2f} {x0:.2f} {h - p:.2f}"
    else:  # right
        my, x0, xm, x1 = h / 2.0, p, w * 0.48, w - p
        d = f"M {x0:.2f} {p:.2f} Q {xm:.2f} {p:.2f} {xm:.2f} {p + 8:.2f} L {xm:.2f} {my - 6:.2f} Q {xm:.2f} {my:.2f} {x1:.2f} {my:.2f} Q {xm:.2f} {my:.2f} {xm:.2f} {my + 6:.2f} L {xm:.2f} {h - p - 8:.2f} Q {xm:.2f} {h - p:.2f} {x0:.2f} {h - p:.2f}"

    body = f'  <path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
    ports = {"left": [0.05, 0.5], "right": [0.95, 0.5], "top": [0.5, 0.05], "bottom": [0.5, 0.95]}
    return _wrap_svg(w, h, body), ports


def gen_block_arrow(
    w: float, h: float, params: dict[str, Any], theme: dict[str, str]
) -> tuple[str, dict[str, list[float]]]:
    """4-directional thick filled block arrow (right, left, up, down)."""
    direction = str(params.get("direction", "right")).lower()  # right, left, up, down
    fill = str(params.get("fill") or theme["primary"])
    stroke = str(params.get("stroke") or theme["stroke"])
    sw = float(params.get("stroke_width", 1.6))
    shaft_ratio = max(0.25, min(0.70, float(params.get("shaft_ratio", 0.44))))
    head_ratio = max(0.25, min(0.65, float(params.get("head_ratio", 0.42))))

    p = 2.0
    x0, y0, x1, y1 = p, p, w - p, h - p
    bw, bh = max(8.0, x1 - x0), max(8.0, y1 - y0)

    if direction == "right":
        hx = x1 - bw * head_ratio
        sy0 = y0 + bh * (1.0 - shaft_ratio) / 2.0
        sy1 = y1 - bh * (1.0 - shaft_ratio) / 2.0
        pts = [(x0, sy0), (hx, sy0), (hx, y0), (x1, (y0 + y1) / 2.0), (hx, y1), (hx, sy1), (x0, sy1)]
    elif direction == "left":
        hx = x0 + bw * head_ratio
        sy0 = y0 + bh * (1.0 - shaft_ratio) / 2.0
        sy1 = y1 - bh * (1.0 - shaft_ratio) / 2.0
        pts = [(x1, sy0), (hx, sy0), (hx, y0), (x0, (y0 + y1) / 2.0), (hx, y1), (hx, sy1), (x1, sy1)]
    elif direction == "down":
        hy = y1 - bh * head_ratio
        sx0 = x0 + bw * (1.0 - shaft_ratio) / 2.0
        sx1 = x1 - bw * (1.0 - shaft_ratio) / 2.0
        pts = [(sx0, y0), (sx1, y0), (sx1, hy), (x1, hy), ((x0 + x1) / 2.0, y1), (x0, hy), (sx0, hy)]
    else:  # up
        hy = y0 + bh * head_ratio
        sx0 = x0 + bw * (1.0 - shaft_ratio) / 2.0
        sx1 = x1 - bw * (1.0 - shaft_ratio) / 2.0
        pts = [(sx0, y1), (sx1, y1), (sx1, hy), (x1, hy), ((x0 + x1) / 2.0, y0), (x0, hy), (sx0, hy)]

    pts_str = " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)
    body = f'  <polygon points="{pts_str}" fill="{fill}" stroke="{stroke}" stroke-width="{sw:.2f}" stroke-linejoin="round"/>'
    ports = {"left": [p / w, 0.5], "right": [(w - p) / w, 0.5], "top": [0.5, p / h], "bottom": [0.5, (h - p) / h]}
    return _wrap_svg(w, h, body), ports


BUILTIN_GENERATORS: dict[str, GeneratorFn] = {
    "rect_block": gen_rect_block,
    "trapezoid_block": gen_trapezoid_block,
    "cuboid_3d": gen_cuboid_3d,
    "stacked_frame": gen_stacked_frame,
    "matrix_grid": gen_matrix_grid,
    "loss_badge": gen_loss_badge,
    "data_slot": gen_data_slot,
    "op_circle_badge": gen_op_circle_badge,
    "bev_plane": gen_bev_plane,
    "voxel_cube": gen_voxel_cube,
    "polar_grid": gen_polar_grid,
    "distribution_curve": gen_distribution_curve,
    "colorbar_scale": gen_colorbar_scale,
    "curly_brace": gen_curly_brace,
    "icon_block_arrow": gen_block_arrow,
}


def get_generator(
    generator_key: str,
    library_dir: Path,
    user_library_dir: Path | None = None,
) -> GeneratorFn:
    """Resolve a built-in atomic generator or a custom generator in user/built-in `parametric/custom/`."""
    if generator_key in BUILTIN_GENERATORS:
        return BUILTIN_GENERATORS[generator_key]

    mod_name = generator_key.removeprefix("custom/")
    search_paths: list[Path] = []
    if user_library_dir:
        search_paths.append(user_library_dir / "parametric" / "custom" / f"{mod_name}.py")
    search_paths.append(library_dir / "parametric" / "custom" / f"{mod_name}.py")

    custom_path = next((p for p in search_paths if p.exists()), None)
    if custom_path is None:
        raise KeyError(
            f"Unknown parametric generator '{generator_key}'. "
            f"Built-ins: {', '.join(sorted(BUILTIN_GENERATORS))}. "
            f"Searched custom paths: {[str(p) for p in search_paths]}"
        )

    spec = importlib.util.spec_from_file_location(f"figbricks_custom_{mod_name}", custom_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load custom generator module: {custom_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    fn = getattr(module, "generate", None)
    if not callable(fn):
        raise AttributeError(f"Custom generator '{custom_path}' must define a callable `generate(w, h, params, theme)`.")
    return fn
