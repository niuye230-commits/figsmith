#!/usr/bin/env python3
"""One-command helper for users to add their own custom SVG asset into FigBricks.

Copies/normalizes a local .svg file into library/static/, generates its
<brick_id>.meta.json with anchor ports, optionally auto-tokenizes dominant
colors into semantic {{primary}}/{{stroke}} theme tokens, validates & registers
it into registry.json, and optionally rebuilds CATALOG.md + docs/index.html.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common import resolve_library_dir, strip_svg_wrapper
from register_brick import ALLOWED_CATEGORIES, ID_RE, validate_brick_meta
from search_bricks import rebuild_registry

HEX_COLOR_RE = re.compile(r"#([0-9a-fA-F]{6})\b")


def _slugify_id(raw: str) -> str:
    slug = re.sub(r"[^a-z0-9_]+", "_", raw.lower()).strip("_")
    if not slug or not slug[0].isalpha():
        slug = "custom_" + slug
    return slug[:60]


def _auto_tokenize_svg(svg_text: str) -> str:
    """Replace top non-white/non-black hex colors with semantic {{primary}} / {{accent}} tokens."""
    hexes = [m.group(0).upper() for m in HEX_COLOR_RE.finditer(svg_text)]
    counts = Counter(h for h in hexes if h not in ("#FFFFFF", "#000000"))
    top_colors = [c for c, _ in counts.most_common(2)]
    out = svg_text
    if len(top_colors) >= 1:
        out = re.sub(re.escape(top_colors[0]), "{{primary}}", out, flags=re.I)
    if len(top_colors) >= 2:
        out = re.sub(re.escape(top_colors[1]), "{{accent}}", out, flags=re.I)
    out = re.sub(r"#000000\b", "{{stroke}}", out, flags=re.I)
    return out


def add_custom_svg_brick(
    svg_source: Path,
    *,
    brick_id: str | None = None,
    name: str | None = None,
    category: str = "icon",
    description: str = "",
    tags: list[str] | None = None,
    domains: list[str] | None = None,
    auto_tokenize: bool = False,
    allow_fixed_colors: bool = True,
    overwrite: bool = False,
    library_dir: Path | None = None,
) -> dict[str, Any]:
    if not svg_source.exists():
        raise FileNotFoundError(f"Source SVG not found: {svg_source}")

    lib_dir = resolve_library_dir(str(library_dir) if library_dir else None)
    static_dir = lib_dir / "static"
    static_dir.mkdir(parents=True, exist_ok=True)

    bid = _slugify_id(brick_id or svg_source.stem)
    if not ID_RE.match(bid):
        raise ValueError(f"Invalid brick id '{bid}'")
    if category not in ALLOWED_CATEGORIES:
        raise ValueError(f"Invalid category '{category}'. Allowed: {sorted(ALLOWED_CATEGORIES)}")

    raw_svg = svg_source.read_text(encoding="utf-8")
    _, vb = strip_svg_wrapper(raw_svg)
    w = max(16, int(round(vb[2])))
    h = max(16, int(round(vb[3])))

    final_svg = _auto_tokenize_svg(raw_svg) if auto_tokenize else raw_svg
    dst_svg = static_dir / f"{bid}.svg"
    dst_meta = static_dir / f"{bid}.meta.json"

    if (dst_svg.exists() or dst_meta.exists()) and not overwrite:
        raise FileExistsError(f"Brick '{bid}' already exists in {static_dir}. Pass --overwrite to replace.")

    dst_svg.write_text(final_svg, encoding="utf-8")

    clean_tags = list(dict.fromkeys([*(tags or []), category, "custom"]))
    meta: dict[str, Any] = {
        "id": bid,
        "name": name or bid.replace("_", " ").title(),
        "kind": "static",
        "tier": "atom",
        "category": category,
        "domains": domains or ["cv", "ml", "general"],
        "tags": clean_tags,
        "description": description or f"Custom reusable SVG brick imported from {svg_source.name}.",
        "defaultSize": {"w": w, "h": h},
        "ports": {
            "left": [0.0, 0.5],
            "right": [1.0, 0.5],
            "top": [0.5, 0.0],
            "bottom": [0.5, 1.0],
        },
        "svgPath": f"static/{bid}.svg",
        "createdAt": str(date.today()),
    }
    dst_meta.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    errors = validate_brick_meta(meta, lib_dir)
    if allow_fixed_colors:
        errors = [e for e in errors if "contains no `{{token}}`" not in e]
    if errors:
        dst_svg.unlink(missing_ok=True)
        dst_meta.unlink(missing_ok=True)
        raise ValueError("SVG brick validation failed:\n  - " + "\n  - ".join(errors))

    reg = rebuild_registry(lib_dir)
    return {
        "id": bid,
        "svg_path": str(dst_svg),
        "meta_path": str(dst_meta),
        "default_size": {"w": w, "h": h},
        "tokenized": "{{" in final_svg,
        "total_bricks": len(reg["bricks"]),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Import any local .svg file as a reusable FigBricks module.")
    parser.add_argument("svg_file", type=Path, help="Path to your source .svg file")
    parser.add_argument("--id", dest="brick_id", default=None, help="Unique snake_case brick ID (default: filename)")
    parser.add_argument("--name", default=None, help="Human-readable display name")
    parser.add_argument("--category", default="icon", choices=sorted(ALLOWED_CATEGORIES), help="Brick category")
    parser.add_argument("--description", default="", help="Short description of when to use this brick")
    parser.add_argument("--tags", default="", help="Comma-separated search tags (e.g. 'radar,sensor,3d')")
    parser.add_argument("--domains", default="cv,ml,general", help="Comma-separated domains")
    parser.add_argument("--auto-tokenize", action="store_true", help="Convert top hex colors to {{primary}}/{{accent}} tokens")
    parser.add_argument("--strict-tokens", action="store_true", help="Require {{token}} theme placeholders")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite if brick ID already exists")
    parser.add_argument("--library", type=Path, default=None, help="Optional custom library directory")
    parser.add_argument("--rebuild-gallery", action="store_true", help="Also rebuild docs/index.html & CATALOG.md")
    args = parser.parse_args(argv)

    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    domains = [d.strip() for d in args.domains.split(",") if d.strip()]

    result = add_custom_svg_brick(
        args.svg_file,
        brick_id=args.brick_id,
        name=args.name,
        category=args.category,
        description=args.description,
        tags=tags,
        domains=domains,
        auto_tokenize=args.auto_tokenize,
        allow_fixed_colors=not args.strict_tokens,
        overwrite=args.overwrite,
        library_dir=args.library,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))

    if args.rebuild_gallery:
        from build_gallery import generate_gallery_html
        from render_catalog import build_catalog_markdown

        repo_root = SCRIPT_DIR.parent.parent.parent
        lib_dir = resolve_library_dir(str(args.library) if args.library else None)
        out_html = repo_root / "docs" / "index.html"
        generate_gallery_html(lib_dir, out_html)
        md = build_catalog_markdown(lib_dir)
        (repo_root / "CATALOG.md").write_text(md, encoding="utf-8")
        print(f"Rebuilt gallery -> {out_html} and CATALOG.md")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
