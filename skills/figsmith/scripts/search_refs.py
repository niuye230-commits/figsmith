#!/usr/bin/env python3
"""L0 zero-dependency reference search CLI for FigSmith.

Filters and ranks metadata registries locally so the host LLM never loads full
registry JSON files into its context window. Automatically discovers optional
local cache registries under ~/.cache/figsmith/registries/*.json (overridable
via FIGSMITH_CACHE_DIR) without polluting the Git repository.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = SKILL_ROOT / "registries" / "manifest.json"


def default_cache_dir() -> Path:
    env_dir = os.environ.get("FIGSMITH_CACHE_DIR")
    return Path(env_dir).expanduser() if env_dir else (Path.home() / ".cache" / "figsmith")


def tokenize(text: str) -> set[str]:
    return {t for t in re.split(r"[^a-z0-9]+", text.lower()) if len(t) >= 2}


def load_all_entries(
    extra_registries: list[Path] | None = None,
    *,
    scope: str = "all",
    source: str | None = None,
    cache_dir: Path | None = None,
) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []

    builtin_by_spec: dict[str, dict[str, Any]] = {}
    if scope in ("all", "builtin"):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        for reg_meta in manifest.get("registries", []):
            reg_path = SKILL_ROOT / reg_meta["path"]
            if not reg_path.exists():
                continue
            data = json.loads(reg_path.read_text(encoding="utf-8"))
            style_guide = reg_meta.get("style_guide", "")
            source_id = data.get("source_id", reg_meta.get("source_id", "unknown"))
            for item in data.get("entries", []):
                enriched = dict(item)
                enriched["_source_id"] = source_id
                enriched["_style_guide"] = style_guide
                enriched["_is_builtin"] = True
                entries.append(enriched)
                if enriched.get("spec_path"):
                    builtin_by_spec[str(enriched["spec_path"])] = enriched

    if scope in ("all", "cache"):
        c_dir = (cache_dir or default_cache_dir()) / "registries"
        if c_dir.exists():
            for jf in sorted(c_dir.glob("*.json")):
                try:
                    data = json.loads(jf.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    continue
                source_id = data.get("source_id", jf.stem)
                style_guide = data.get("style_guide", "")
                for item in data.get("entries", []):
                    spec_p = str(item.get("spec_path", ""))
                    # When scope=="all" and no explicit --source filter, merge cached local_image_path onto matching built-in spec
                    if scope == "all" and not source and spec_p and spec_p in builtin_by_spec:
                        target = builtin_by_spec[spec_p]
                        if item.get("local_image_path") and not target.get("local_image_path"):
                            target["local_image_path"] = item["local_image_path"]
                        continue
                    enriched = dict(item)
                    enriched["_source_id"] = source_id
                    enriched["_style_guide"] = style_guide
                    enriched["_is_builtin"] = False
                    entries.append(enriched)

    for extra_path in extra_registries or []:
        if extra_path.exists():
            data = json.loads(extra_path.read_text(encoding="utf-8"))
            source_id = data.get("source_id", extra_path.stem)
            for item in data.get("entries", []):
                enriched = dict(item)
                enriched["_source_id"] = source_id
                enriched["_style_guide"] = ""
                enriched["_is_builtin"] = False
                entries.append(enriched)

    return entries


def score_entry(
    entry: dict[str, Any],
    *,
    query_tokens: set[str],
    domain: str | None = None,
    role: str | None = None,
    venue: str | None = None,
    primitive: str | None = None,
    column_fit: str | None = None,
    source: str | None = None,
) -> float:
    # Hard filters first when explicitly provided
    score = 0.0
    if source:
        if entry.get("_source_id", "").lower() != source.lower():
            return -1.0
        score += 2.0
    if column_fit:
        if entry.get("column_fit", "").lower() != column_fit.lower():
            return -1.0
        score += 2.0
    if venue:
        if entry.get("venue", "").lower() != venue.lower():
            return -1.0
        score += 3.0

    entry_domains = {d.lower() for d in entry.get("domain", [])}
    entry_roles = {r.lower() for r in entry.get("role", [])}
    entry_layouts = {l.lower() for l in entry.get("layout_skeleton", [])}
    entry_primitives = {p.lower() for p in entry.get("primitives", [])}

    if domain:
        d_low = domain.lower()
        if d_low in entry_domains or any(d_low in d for d in entry_domains):
            score += 5.0
        else:
            return -1.0

    if role:
        r_low = role.lower()
        if r_low in entry_roles or any(r_low in r for r in entry_roles):
            score += 5.0
        else:
            score -= 1.0

    if primitive:
        p_low = primitive.lower()
        if any(p_low in p for p in entry_primitives):
            score += 4.0
        else:
            return -1.0

    if query_tokens:
        title_tokens = tokenize(entry.get("title", ""))
        caption_tokens = tokenize(entry.get("caption", ""))
        domain_tokens = set().union(*(tokenize(d) for d in entry_domains)) if entry_domains else set()
        role_tokens = set().union(*(tokenize(r) for r in entry_roles)) if entry_roles else set()
        layout_tokens = set().union(*(tokenize(l) for l in entry_layouts)) if entry_layouts else set()
        prim_tokens = set().union(*(tokenize(p) for p in entry_primitives)) if entry_primitives else set()
        id_tokens = tokenize(entry.get("id", ""))
        venue_tokens = tokenize(entry.get("venue", ""))

        score += 3.0 * len(query_tokens & title_tokens)
        score += 2.5 * len(query_tokens & domain_tokens)
        score += 2.0 * len(query_tokens & role_tokens)
        score += 2.0 * len(query_tokens & prim_tokens)
        score += 1.5 * len(query_tokens & layout_tokens)
        score += 1.5 * len(query_tokens & venue_tokens)
        score += 2.0 * len(query_tokens & id_tokens)
        score += 1.5 * len(query_tokens & caption_tokens)

    # Small deterministic baseline when no filters/query specified
    if not any([query_tokens, domain, role, venue, primitive, column_fit, source]):
        score = 1.0

    # Slight priority boost for built-in curated 4-dimension specs when scores tie
    if score > 0 and entry.get("_is_builtin"):
        score += 1.5

    return score


def search_references(
    *,
    query: str = "",
    domain: str | None = None,
    role: str | None = None,
    venue: str | None = None,
    primitive: str | None = None,
    column_fit: str | None = None,
    source: str | None = None,
    scope: str = "all",
    top: int = 5,
    extra_registries: list[Path] | None = None,
    cache_dir: Path | None = None,
) -> list[dict[str, Any]]:
    entries = load_all_entries(extra_registries=extra_registries, scope=scope, source=source, cache_dir=cache_dir)
    q_tokens = tokenize(query) if query else set()

    scored: list[tuple[float, str, dict[str, Any]]] = []
    for entry in entries:
        s = score_entry(
            entry,
            query_tokens=q_tokens,
            domain=domain,
            role=role,
            venue=venue,
            primitive=primitive,
            column_fit=column_fit,
            source=source,
        )
        if s > 0:
            scored.append((s, entry["id"], entry))

    scored.sort(key=lambda item: (-item[0], item[1]))
    results: list[dict[str, Any]] = []
    for s, _, e in scored[: max(1, top)]:
        cs = e.get("color_scheme") or {}
        results.append(
            {
                "id": e["id"],
                "source": e.get("_source_id", "unknown"),
                "score": round(s, 2),
                "title": e["title"],
                "venue": e["venue"],
                "column_fit": e.get("column_fit", "double"),
                "role": e.get("role", []),
                "layout": e.get("layout_skeleton", []),
                "palette_primary": cs.get("primary", []),
                "palette_accent": cs.get("accent", []),
                "spec_path": e.get("spec_path", ""),
                "local_image_path": e.get("local_image_path", ""),
                "style_guide": e.get("_style_guide", ""),
            }
        )
    return results


def format_table(results: list[dict[str, Any]]) -> str:
    if not results:
        return "No matching reference specs found. Try broadening --query or omitting --domain/--venue."
    lines = [
        f"Found {len(results)} reference(s) (read only top 1-2 specs or view <=2 cached images):",
        "",
        "| ID | Source | Score | Venue | Fit | Role | Spec / Local Image |",
        "| :--- | :--- | ---: | :--- | :--- | :--- | :--- |",
    ]
    for r in results:
        roles = ", ".join(r["role"][:2])
        if r["spec_path"] and r["local_image_path"]:
            ref_target = f"{r['spec_path']} (+img)"
        else:
            ref_target = r["spec_path"] or r["local_image_path"]
        lines.append(
            f"| `{r['id']}` | {r['source']} | {r['score']} | {r['venue']} | {r['column_fit']} | {roles} | `{ref_target}` |"
        )
    guides = sorted({f"`{r['style_guide']}`" for r in results if r["style_guide"]})
    if guides:
        lines.append("")
        lines.append("Recommended style guides: " + ", ".join(guides))
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Search FigSmith reference specs and local cached image libraries.")
    p.add_argument("--query", "-q", default="", help="Free-text keywords (e.g., 'object detection query decoder')")
    p.add_argument("--domain", "-d", default=None, help="Domain filter (e.g., cv, ml, multimodal, vision_perception)")
    p.add_argument("--role", "-r", default=None, help="Figure role (e.g., pipeline_overview, module_architecture)")
    p.add_argument("--venue", "-v", default=None, help="Venue filter (e.g., CVPR, ICCV, NeurIPS, ICML, ICLR)")
    p.add_argument("--primitive", "-p", default=None, help="Visual primitive tag (e.g., feature-pyramid, operator-badge)")
    p.add_argument("--column-fit", default=None, choices=["single", "double", "slide"], help="Column fit filter")
    p.add_argument("--source", default=None, help="Source filter (e.g., cvf, neurips, paperbanana_local)")
    p.add_argument("--scope", choices=["all", "builtin", "cache"], default="all", help="Search built-in specs, local cache, or both")
    p.add_argument("--top", "-k", type=int, default=5, help="Max results to return (default: 5)")
    p.add_argument("--extra-registry", action="append", type=Path, default=[], help="Optional extra user_custom.json")
    p.add_argument("--format", choices=["table", "json"], default="table", help="Output format")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    results = search_references(
        query=args.query,
        domain=args.domain,
        role=args.role,
        venue=args.venue,
        primitive=args.primitive,
        column_fit=args.column_fit,
        source=args.source,
        scope=args.scope,
        top=args.top,
        extra_registries=args.extra_registry,
    )
    if args.format == "json":
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print(format_table(results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
