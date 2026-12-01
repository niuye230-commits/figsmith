#!/usr/bin/env python3
"""Search, inspect, and rebuild the FigBricks component registry."""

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
    _scan_library_entries,
    load_brick_meta,
    load_registry,
    resolve_library_layers,
    resolve_user_library_dir,
    save_registry,
)


def rebuild_registry(library_dir: Path, *, origin: str = "builtin") -> dict[str, Any]:
    """Scan `static/*.meta.json`, `parametric/*.meta.json`, and `composites/*.composite.json`."""
    entries = _scan_library_entries(library_dir, origin=origin)
    reg = {"version": 1, "bricks": entries}
    save_registry(library_dir, reg)
    return reg


def search_bricks(
    library_dir: Path,
    *,
    user_library_dir: Path | None = None,
    query: str | None = None,
    category: str | None = None,
    kind: str | None = None,
    tier: str | None = None,
    tag: str | None = None,
    top_k: int = 40,
) -> list[dict[str, Any]]:
    reg = load_registry(library_dir, user_library_dir=user_library_dir)
    bricks = reg.get("bricks", [])
    tokens = [t.lower() for t in (query or "").split() if t.strip()]

    scored: list[tuple[int, dict[str, Any]]] = []
    for b in bricks:
        if category and b.get("category") != category:
            continue
        if kind and b.get("kind") != kind:
            continue
        if tier and b.get("tier", "composite" if b.get("kind") == "composite" else "atom") != tier:
            continue
        if tag and tag.lower() not in [t.lower() for t in b.get("tags", [])]:
            continue

        if not tokens:
            scored.append((1, b))
            continue

        haystack_id = b.get("id", "").lower()
        haystack_name = b.get("name", "").lower()
        haystack_tags = " ".join(b.get("tags", [])).lower()
        haystack_desc = b.get("description", "").lower()
        haystack_cat = b.get("category", "").lower()

        score = 0
        for tok in tokens:
            if tok == haystack_id:
                score += 10
            elif tok in haystack_id:
                score += 6
            if tok in haystack_name:
                score += 5
            if tok in haystack_tags:
                score += 4
            if tok in haystack_cat:
                score += 3
            if tok in haystack_desc:
                score += 2
        if score > 0:
            scored.append((score, b))

    scored.sort(key=lambda item: (-item[0], item[1]["id"]))
    return [b for _, b in scored[:top_k]]


def main() -> int:
    parser = argparse.ArgumentParser(description="Search and inspect FigBricks component library.")
    parser.add_argument("--library", help="Optional override built-in library directory")
    parser.add_argument("--user-library", help="Optional override user overlay library directory")
    parser.add_argument("-q", "--query", help="Keyword query (space-separated)")
    parser.add_argument("--category", help="Filter by category")
    parser.add_argument("--kind", choices=["static", "parametric", "composite"], help="Filter by kind")
    parser.add_argument("--tier", choices=["atom", "composite"], help="Filter by tier (atom vs composite)")
    parser.add_argument("--tag", help="Filter by tag")
    parser.add_argument("--top-k", type=int, default=40, help="Max results")
    parser.add_argument("--show", help="Show full metadata & paramsSchema for one brick ID")
    parser.add_argument("--rebuild", action="store_true", help="Rebuild registry.json in built-in (or --library) directory")
    parser.add_argument("--rebuild-user", action="store_true", help="Rebuild registry.json in user overlay directory")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    library_dir, user_library_dir = resolve_library_layers(args.library, args.user_library)

    if args.rebuild:
        reg = rebuild_registry(library_dir, origin="builtin")
        print(f"Rebuilt registry.json with {len(reg['bricks'])} bricks in {library_dir}")
        return 0

    if args.rebuild_user:
        u_dir = user_library_dir or resolve_user_library_dir(args.user_library)
        reg = rebuild_registry(u_dir, origin="user")
        print(f"Rebuilt user overlay registry.json with {len(reg['bricks'])} bricks in {u_dir}")
        return 0

    if args.show:
        meta = load_brick_meta(args.show, library_dir, user_library_dir=user_library_dir)
        print(json.dumps(meta, indent=2, ensure_ascii=False))
        return 0

    results = search_bricks(
        library_dir,
        user_library_dir=user_library_dir,
        query=args.query,
        category=args.category,
        kind=args.kind,
        tier=args.tier,
        tag=args.tag,
        top_k=args.top_k,
    )
    if args.json:
        cleaned = [{k: v for k, v in r.items() if not k.startswith("_")} for r in results]
        print(json.dumps(cleaned, indent=2, ensure_ascii=False))
        return 0

    if not results:
        print("No matching bricks found.")
        return 0

    user_note = f" + user overlay {user_library_dir}" if (user_library_dir and user_library_dir.exists()) else ""
    print(f"Found {len(results)} brick(s) in {library_dir}{user_note}:\n")
    for b in results:
        sz = b["defaultSize"]
        tier_lbl = b.get("tier", "atom")
        origin_tag = " [user]" if b.get("origin") == "user" else ""
        tags = ", ".join(b.get("tags", [])[:5])
        extra = f" | uses: {', '.join(b['usesAtoms'])}" if b.get("usesAtoms") else ""
        print(f"- {b['id']} [{tier_lbl}:{b['kind']}/{b['category']}]{origin_tag} ({sz['w']}x{sz['h']}) — {b['name']}")
        print(f"    {b['description']}")
        if tags or extra:
            print(f"    tags: {tags} | ports: {', '.join(b.get('ports', []))}{extra}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
