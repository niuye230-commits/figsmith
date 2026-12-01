#!/usr/bin/env python3
"""Validate and register a static or parametric brick into FigBricks library."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common import (
    render_svg_to_png,
    resolve_library_layers,
    resolve_theme,
    validate_svg_string,
)
from render_brick import add_port_overlay, instantiate_brick
from search_bricks import rebuild_registry

ID_RE = re.compile(r"^[a-z][a-z0-9_]{1,63}$")
ALLOWED_CATEGORIES = {
    "tensor",
    "backbone",
    "attention",
    "sequence",
    "operator",
    "badge",
    "icon",
    "container",
    "data_slot",
    "science_device",
    "recipe",
    "custom",
}


def validate_brick_meta(
    meta: dict[str, Any],
    library_dir: Path,
    user_library_dir: Path | None = None,
) -> list[str]:
    errors: list[str] = []
    for req in ("id", "name", "kind", "category", "description", "defaultSize", "ports"):
        if req not in meta:
            errors.append(f"Missing required metadata field: '{req}'.")
    if errors:
        return errors

    if not ID_RE.match(str(meta["id"])):
        errors.append(f"Invalid brick id '{meta['id']}': must match ^[a-z][a-z0-9_]{{1,63}}$.")
    if meta["kind"] not in ("static", "parametric", "composite"):
        errors.append(f"Invalid kind '{meta['kind']}': must be 'static', 'parametric', or 'composite'.")
    if meta["category"] not in ALLOWED_CATEGORIES:
        errors.append(f"Invalid category '{meta['category']}'. Allowed: {sorted(ALLOWED_CATEGORIES)}")

    sz = meta["defaultSize"]
    if not isinstance(sz, dict) or sz.get("w", 0) <= 0 or sz.get("h", 0) <= 0:
        errors.append("defaultSize must be {'w': >0, 'h': >0}.")

    ports = meta["ports"]
    if not isinstance(ports, dict) or not ports:
        errors.append("ports must be a non-empty object mapping portName -> [u, v].")
    else:
        for pname, uv in ports.items():
            if (
                not isinstance(uv, list)
                or len(uv) != 2
                or not all(isinstance(v, (int, float)) and -0.2 <= v <= 1.2 for v in uv)
            ):
                errors.append(f"Port '{pname}' must be [u, v] with values in [-0.2, 1.2].")

    if meta["kind"] == "static":
        svg_rel = meta.get("svgPath") or f"static/{meta['id']}.svg"
        svg_candidates = [p / svg_rel for p in ([user_library_dir, library_dir] if user_library_dir else [library_dir])]
        svg_path = next((p for p in svg_candidates if p.exists()), None)
        if svg_path is None:
            errors.append(f"Static SVG file not found in {[str(p) for p in svg_candidates]}")
        else:
            raw = svg_path.read_text(encoding="utf-8")
            theme = resolve_theme("cvpr_blue")
            try:
                svg_out, _, _, _, _ = instantiate_brick(
                    meta["id"], library_dir=library_dir, user_library_dir=user_library_dir, theme=theme
                )
                errors.extend(validate_svg_string(svg_out))
            except Exception as exc:
                errors.append(f"Static brick instantiation failed: {exc}")
            if "{{" not in raw:
                errors.append(
                    "Warning-as-error: static SVG contains no `{{token}}` theme placeholders; "
                    "use semantic tokens like {{primary}}, {{primary_light}}, {{stroke}}, {{text}} for reusability."
                )
    elif meta["kind"] == "parametric":
        theme = resolve_theme("cvpr_blue")
        try:
            svg_out, _, _, _, _ = instantiate_brick(
                meta["id"], library_dir=library_dir, user_library_dir=user_library_dir, theme=theme
            )
            errors.extend(validate_svg_string(svg_out))
        except Exception as exc:
            errors.append(f"Parametric brick instantiation failed: {exc}")
    elif meta["kind"] == "composite":
        recipe = meta.get("recipe")
        if not isinstance(recipe, dict) or not recipe.get("bricks"):
            errors.append("Composite brick must define a non-empty `recipe.bricks` list.")
        else:
            theme = resolve_theme("cvpr_blue")
            try:
                svg_out, _, _, _, _ = instantiate_brick(
                    meta["id"], library_dir=library_dir, user_library_dir=user_library_dir, theme=theme
                )
                errors.extend(validate_svg_string(svg_out))
            except Exception as exc:
                errors.append(f"Composite brick expansion failed: {exc}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and register a FigBricks component.")
    parser.add_argument("meta_path", help="Path to <brick_id>.meta.json or .composite.json")
    parser.add_argument("--library", help="Optional override built-in library directory")
    parser.add_argument("--user-library", help="Optional override user overlay library directory")
    parser.add_argument("--preview-png", help="Optional path to save a QA preview PNG with port overlay")
    parser.add_argument("--allow-fixed-colors", action="store_true", help="Allow static SVG without {{token}} placeholders")
    args = parser.parse_args()

    meta_path = Path(args.meta_path).resolve()
    if not meta_path.exists():
        print(f"ERROR: metadata file not found: {meta_path}", file=sys.stderr)
        return 1

    # Detect which library root owns `meta_path` (parent of static/parametric/composites)
    owning_lib = meta_path.parent.parent.resolve()
    library_dir, user_library_dir = resolve_library_layers(args.library, args.user_library)
    if owning_lib != library_dir and owning_lib != user_library_dir:
        user_library_dir = owning_lib

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    if "provenance" not in meta:
        meta["provenance"] = {"addedAt": date.today().isoformat()}
        meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    errors = validate_brick_meta(meta, library_dir, user_library_dir=user_library_dir)
    if args.allow_fixed_colors:
        errors = [e for e in errors if not e.startswith("Warning-as-error: static SVG contains no")]

    if errors:
        print(f"Validation FAILED for {meta.get('id', meta_path.name)}:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    origin = "user" if owning_lib != library_dir else "builtin"
    reg = rebuild_registry(owning_lib, origin=origin)
    print(f"Validated and registered '{meta['id']}' ({meta['kind']}/{meta['category']}, {origin}) in {owning_lib}. Entries here: {len(reg['bricks'])}")

    if args.preview_png:
        theme = resolve_theme("cvpr_blue")
        svg_out, w, h, ports, _ = instantiate_brick(
            meta["id"], library_dir=library_dir, user_library_dir=user_library_dir, theme=theme
        )
        overlay = add_port_overlay(svg_out, w, h, ports)
        out_png = render_svg_to_png(overlay, Path(args.preview_png), scale=2.5, background="#FFFFFF")
        print(f"Saved QA preview with ports: {out_png}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
