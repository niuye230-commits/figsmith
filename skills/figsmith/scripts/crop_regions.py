#!/usr/bin/env python3
"""Generate enlarged detail crops from whole.png for dual-scale Visual Critic QA."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

from PIL import Image


def _safe_slug(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", name).strip("_") or "region"


def _compute_auto_regions(scene: dict[str, Any], max_crops: int = 4) -> list[tuple[str, tuple[float, float, float, float]]]:
    """Select meaningful detail regions from panelBounds or horizontal/vertical quadrants."""
    w = float(scene["width"])
    h = float(scene["height"])
    panel_bounds = scene.get("panelBounds") or {}

    if panel_bounds:
        regions: list[tuple[str, tuple[float, float, float, float]]] = []
        for pname, bounds in list(panel_bounds.items())[:max_crops]:
            bx, by, bw, bh = [float(v) for v in bounds]
            regions.append((_safe_slug(pname), (bx, by, bw, bh)))
        return regions

    # Fallback: split wide figures horizontally into up to 3 overlapping strips,
    # or square/tall figures into 2x2 quadrants, ranked by text+svg node density.
    nodes = scene.get("nodes", [])
    candidates: list[tuple[str, tuple[float, float, float, float]]] = []
    if w / max(h, 1.0) >= 1.6:
        cols = min(3, max_crops)
        seg_w = w / cols
        pad = w * 0.03
        for c in range(cols):
            rx = max(0.0, c * seg_w - pad)
            rw = min(w - rx, seg_w + 2 * pad)
            candidates.append((f"zone_{c+1}", (rx, 0.0, rw, h)))
    else:
        hw, hh = w / 2.0, h / 2.0
        candidates = [
            ("top_left", (0.0, 0.0, hw, hh)),
            ("top_right", (hw, 0.0, hw, hh)),
            ("bottom_left", (0.0, hh, hw, hh)),
            ("bottom_right", (hw, hh, hw, hh)),
        ]

    def density(box: tuple[float, float, float, float]) -> int:
        bx, by, bw, bh = box
        count = 0
        for n in nodes:
            if n.get("type") not in ("text", "svg"):
                continue
            cx = float(n["x"]) + float(n["w"]) / 2.0
            cy = float(n["y"]) + float(n["h"]) / 2.0
            if bx <= cx <= bx + bw and by <= cy <= by + bh:
                count += 1
        return count

    ranked = sorted(candidates, key=lambda item: -density(item[1]))
    return ranked[:max_crops]


def crop_regions(
    image_path: Path,
    out_dir: Path,
    *,
    scene: dict[str, Any] | None = None,
    explicit_regions: list[tuple[str, tuple[float, float, float, float]]] | None = None,
    padding_ratio: float = 0.04,
    min_width: int = 900,
    max_crops: int = 4,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    with Image.open(image_path) as im:
        img_w, img_h = im.size
        canvas_w = float(scene["width"]) if scene else float(img_w)
        canvas_h = float(scene["height"]) if scene else float(img_h)
        sx = img_w / canvas_w
        sy = img_h / canvas_h

        if explicit_regions:
            regions = explicit_regions
        elif scene:
            regions = _compute_auto_regions(scene, max_crops=max_crops)
        else:
            regions = [("left_half", (0, 0, canvas_w / 2, canvas_h)), ("right_half", (canvas_w / 2, 0, canvas_w / 2, canvas_h))]

        manifest_items: list[dict[str, Any]] = []
        for idx, (label, (rx, ry, rw, rh)) in enumerate(regions, start=1):
            pad_x = rw * padding_ratio
            pad_y = rh * padding_ratio
            left = max(0, int(round((rx - pad_x) * sx)))
            top = max(0, int(round((ry - pad_y) * sy)))
            right = min(img_w, int(round((rx + rw + pad_x) * sx)))
            bottom = min(img_h, int(round((ry + rh + pad_y) * sy)))

            if right <= left or bottom <= top:
                continue

            crop_im = im.crop((left, top, right, bottom))
            if crop_im.width < min_width and crop_im.width > 0:
                upscale = min_width / crop_im.width
                crop_im = crop_im.resize(
                    (int(round(crop_im.width * upscale)), int(round(crop_im.height * upscale))),
                    Image.Resampling.LANCZOS,
                )

            crop_name = f"crop_{idx:02d}_{_safe_slug(label)}.png"
            crop_path = out_dir / crop_name
            crop_im.save(crop_path, format="PNG")
            manifest_items.append(
                {
                    "name": label,
                    "path": str(crop_path),
                    "canvas_box": [rx, ry, rw, rh],
                    "pixel_size": [crop_im.width, crop_im.height],
                }
            )

    manifest = {"source_image": str(image_path), "crops": manifest_items}
    (out_dir / "crops_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest


def _parse_region_arg(raw: str) -> tuple[str, tuple[float, float, float, float]]:
    if ":" in raw:
        name, coords = raw.split(":", 1)
    else:
        name, coords = "custom", raw
    vals = [float(v.strip()) for v in coords.split(",")]
    if len(vals) != 4:
        raise argparse.ArgumentTypeError(f"Region must have 4 numbers x,y,w,h: {raw}")
    return name, (vals[0], vals[1], vals[2], vals[3])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create enlarged detail crops for dual-scale Visual Critic QA.")
    parser.add_argument("image", type=Path, help="Path to whole.png")
    parser.add_argument("--scene", type=Path, default=None, help="Optional scene.json for panel/density-guided cropping")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory for cropped PNGs")
    parser.add_argument("--region", action="append", default=[], help="Explicit region 'name:x,y,w,h' in canvas coords")
    parser.add_argument("--max-crops", type=int, default=4, help="Maximum auto crops (default: 4)")
    parser.add_argument("--min-width", type=int, default=900, help="Upscale small crops to this min pixel width")
    args = parser.parse_args(argv)

    scene_data = json.loads(args.scene.read_text(encoding="utf-8")) if args.scene else None
    explicit = [_parse_region_arg(r) for r in args.region] if args.region else None
    manifest = crop_regions(
        args.image,
        args.out_dir,
        scene=scene_data,
        explicit_regions=explicit,
        min_width=args.min_width,
        max_crops=args.max_crops,
    )
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
