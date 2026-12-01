#!/usr/bin/env python3
"""Instantiate and render a single FigBricks component (static or parametric)
with theme substitution, custom parameters, and optional PNG / port-overlay output."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common import (
    load_brick_meta,
    render_svg_to_png,
    resolve_library_layers,
    resolve_theme,
    strip_svg_wrapper,
    substitute_tokens,
)
from generators import get_generator


def instantiate_brick(
    brick_id: str,
    *,
    library_dir: Path,
    user_library_dir: Path | None = None,
    theme: dict[str, str],
    w: float | None = None,
    h: float | None = None,
    params: dict[str, Any] | None = None,
) -> tuple[str, float, float, dict[str, list[float]], dict[str, Any]]:
    """Instantiate a brick (from user overlay or built-in library) and return (standalone_svg, w, h, ports, meta)."""
    if brick_id == "raw_svg":
        p = params or {}
        raw_svg = str(p.get("svg") or "")
        if not raw_svg:
            raise ValueError("`raw_svg` escape-hatch brick requires `params.svg`.")
        rendered = substitute_tokens(raw_svg, theme, p)
        inner, vb = strip_svg_wrapper(rendered)
        out_w = float(w) if w is not None else vb[2]
        out_h = float(h) if h is not None else vb[3]
        vb_str = f"{vb[0]:g} {vb[1]:g} {vb[2]:g} {vb[3]:g}"
        standalone = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{out_w:.2f}" height="{out_h:.2f}" viewBox="{vb_str}">\n'
            f"{inner}\n</svg>"
        )
        ports = dict(p.get("ports") or {"left": [0.02, 0.5], "right": [0.98, 0.5], "top": [0.5, 0.02], "bottom": [0.5, 0.98]})
        return standalone, out_w, out_h, ports, {"id": "raw_svg", "kind": "static", "category": "custom"}

    meta = load_brick_meta(brick_id, library_dir, user_library_dir=user_library_dir)
    brick_root = Path(meta.get("_libraryDir") or library_dir)
    default_w = float(meta["defaultSize"]["w"])
    default_h = float(meta["defaultSize"]["h"])
    out_w = float(w) if w is not None else default_w
    out_h = float(h) if h is not None else default_h

    merged_params: dict[str, Any] = {}
    for k, spec in (meta.get("paramsSchema") or {}).items():
        if isinstance(spec, dict) and "default" in spec:
            merged_params[k] = spec["default"]
        elif not isinstance(spec, dict):
            merged_params[k] = spec
    if params:
        merged_params.update(params)

    kind = meta["kind"]
    ports = dict(meta.get("ports") or {})

    if kind == "static":
        svg_rel = meta.get("svgPath") or f"static/{brick_id}.svg"
        svg_path = brick_root / svg_rel
        if not svg_path.exists():
            raise FileNotFoundError(f"Static SVG file missing for '{brick_id}': {svg_path}")
        raw_svg = svg_path.read_text(encoding="utf-8")
        rendered = substitute_tokens(raw_svg, theme, merged_params)
        inner, vb = strip_svg_wrapper(rendered)
        vb_str = f"{vb[0]:g} {vb[1]:g} {vb[2]:g} {vb[3]:g}"
        standalone = (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{out_w:.2f}" height="{out_h:.2f}" viewBox="{vb_str}">\n'
            f"{inner}\n"
            f"</svg>"
        )
        return standalone, out_w, out_h, ports, meta

    if kind == "parametric":
        gen_key = meta.get("generator") or brick_id
        gen_fn = get_generator(gen_key, library_dir, user_library_dir=user_library_dir)
        standalone, gen_ports = gen_fn(out_w, out_h, merged_params, theme)
        ports.update(gen_ports)
        return standalone, out_w, out_h, ports, meta

    if kind == "composite":
        from assemble_figure import compile_assembly

        mini_spec = {
            "version": 1,
            "id": f"preview_{brick_id}",
            "title": meta["name"],
            "canvas": {"w": out_w, "h": out_h, "background": "none"},
            "theme": {"preset": "cvpr_blue", "overrides": dict(theme)},
            "bricks": [
                {
                    "id": "root",
                    "brick": brick_id,
                    "x": 0,
                    "y": 0,
                    "w": out_w,
                    "h": out_h,
                    "params": merged_params,
                }
            ],
        }
        standalone, _ = compile_assembly(
            mini_spec,
            library_dir=library_dir,
            user_library_dir=user_library_dir,
            show_ports=False,
        )
        return standalone, out_w, out_h, ports, meta

    raise ValueError(f"Unsupported brick kind '{kind}' for '{brick_id}'.")


def add_port_overlay(svg_text: str, w: float, h: float, ports: dict[str, list[float]]) -> str:
    """Wrap SVG with visible red anchor dots & labels for visual QA."""
    inner, vb = strip_svg_wrapper(svg_text)
    pad = 24.0
    tw, th = w + 2 * pad, h + 2 * pad
    vb_str = f"{vb[0]:g} {vb[1]:g} {vb[2]:g} {vb[3]:g}"
    dots = [
        f'  <rect x="0" y="0" width="{tw:.2f}" height="{th:.2f}" fill="#FFFFFF"/>',
        f'  <rect x="{pad:.2f}" y="{pad:.2f}" width="{w:.2f}" height="{h:.2f}" fill="none" stroke="#94A3B8" stroke-width="0.8" stroke-dasharray="3 2"/>',
        f'  <svg x="{pad:.2f}" y="{pad:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="{vb_str}">\n{inner}\n  </svg>',
    ]
    for pname, uv in ports.items():
        px = pad + uv[0] * w
        py = pad + uv[1] * h
        dots.append(f'  <circle cx="{px:.2f}" cy="{py:.2f}" r="3.2" fill="#EF4444" stroke="#FFFFFF" stroke-width="1"/>')
        dots.append(
            f'  <text x="{px + 5:.2f}" y="{py - 4:.2f}" font-family="Arial, sans-serif" '
            f'font-size="8.5" font-weight="700" fill="#DC2626">{pname}</text>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{tw:.2f}" height="{th:.2f}" viewBox="0 0 {tw:.2f} {th:.2f}">\n'
        + "\n".join(dots)
        + "\n</svg>"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Instantiate and render a single FigBricks component.")
    parser.add_argument("brick_id", help="Brick ID from registry.json")
    parser.add_argument("--library", help="Optional override built-in library directory")
    parser.add_argument("--user-library", help="Optional override user overlay library directory")
    parser.add_argument("--theme", default="cvpr_blue", help="Theme preset name")
    parser.add_argument("--theme-overrides", help="JSON dict of theme color overrides")
    parser.add_argument("--w", type=float, help="Override output width")
    parser.add_argument("--h", type=float, help="Override output height")
    parser.add_argument("--params", help="JSON dict of brick parameters")
    parser.add_argument("--out-svg", required=True, help="Output SVG file path")
    parser.add_argument("--out-png", help="Optional output PNG preview path")
    parser.add_argument("--scale", type=float, default=2.5, help="PNG render scale factor")
    parser.add_argument("--show-ports", action="store_true", help="Overlay named anchor ports for QA")
    args = parser.parse_args()

    library_dir, user_library_dir = resolve_library_layers(args.library, args.user_library)
    overrides = json.loads(args.theme_overrides) if args.theme_overrides else None
    params = json.loads(args.params) if args.params else None
    theme = resolve_theme(args.theme, overrides)

    svg_text, w, h, ports, _ = instantiate_brick(
        args.brick_id,
        library_dir=library_dir,
        user_library_dir=user_library_dir,
        theme=theme,
        w=args.w,
        h=args.h,
        params=params,
    )
    if args.show_ports:
        svg_text = add_port_overlay(svg_text, w, h, ports)

    out_svg = Path(args.out_svg)
    out_svg.parent.mkdir(parents=True, exist_ok=True)
    out_svg.write_text(svg_text, encoding="utf-8")
    print(f"Wrote SVG: {out_svg} ({w:.0f}x{h:.0f})")

    if args.out_png:
        out_png = render_svg_to_png(svg_text, Path(args.out_png), scale=args.scale, background="#FFFFFF")
        print(f"Wrote PNG: {out_png}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
