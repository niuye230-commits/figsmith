#!/usr/bin/env python3
"""Zero-dependency cross-platform installer for FigSmith Agent Skill.

Supports Antigravity, OpenAI Codex CLI, and Claude Code at either global
(user-level) or project (workspace-level) scope, with copy or symlink mode,
dry-run previews, and clean uninstallation.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path
from typing import Any

SKILL_NAME = "figsmith"
REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_SOURCE = REPO_ROOT / "skills" / SKILL_NAME

IGNORE_PATTERNS = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".DS_Store", "Thumbs.db")


def resolve_target_paths(
    targets: list[str],
    *,
    scope: str,
    home_dir: Path,
    project_dir: Path,
) -> list[tuple[str, Path]]:
    """Return deduplicated list of (label, destination_skill_dir) pairs."""
    mapping_global: dict[str, Path] = {
        "antigravity": home_dir / ".gemini" / "config" / "skills" / SKILL_NAME,
        "codex": home_dir / ".codex" / "skills" / SKILL_NAME,
        "claude": home_dir / ".claude" / "skills" / SKILL_NAME,
    }
    # Antigravity & Codex both discover project-level `.agents/skills/` natively
    mapping_project: dict[str, Path] = {
        "antigravity": project_dir / ".agents" / "skills" / SKILL_NAME,
        "codex": project_dir / ".agents" / "skills" / SKILL_NAME,
        "claude": project_dir / ".claude" / "skills" / SKILL_NAME,
    }

    selected_map = mapping_global if scope == "global" else mapping_project

    expanded: list[str] = []
    if "all" in targets:
        expanded = ["antigravity", "codex", "claude"]
    elif "auto" in targets:
        if (home_dir / ".gemini").exists():
            expanded.append("antigravity")
        if (home_dir / ".codex").exists() or (home_dir / ".agents").exists():
            expanded.append("codex")
        if (home_dir / ".claude").exists():
            expanded.append("claude")
        if not expanded:
            # Sensible default when no host directory exists yet
            expanded = ["antigravity", "codex", "claude"]
    else:
        for t in targets:
            if t not in selected_map:
                raise ValueError(f"Unknown target host: {t}")
            if t not in expanded:
                expanded.append(t)

    # Deduplicate destinations (e.g., antigravity + codex share .agents/skills/ at project scope)
    dedup: dict[Path, list[str]] = {}
    for host in expanded:
        dest = selected_map[host]
        dedup.setdefault(dest, []).append(host)

    return [("+".join(hosts), dest) for dest, hosts in dedup.items()]


def _remove_existing(dest: Path) -> None:
    if dest.is_symlink() or dest.is_file():
        dest.unlink()
    elif dest.exists():
        shutil.rmtree(dest)


def install_skill(
    targets: list[str],
    *,
    scope: str = "global",
    mode: str = "copy",
    force: bool = False,
    dry_run: bool = False,
    home_dir: Path | None = None,
    project_dir: Path | None = None,
    source_dir: Path | None = None,
) -> list[dict[str, Any]]:
    src = (source_dir or SKILL_SOURCE).resolve()
    if not (src / "SKILL.md").exists():
        raise FileNotFoundError(f"Valid skill source not found at {src}")

    home = (home_dir or Path.home()).resolve()
    proj = (project_dir or Path.cwd()).resolve()
    plan = resolve_target_paths(targets, scope=scope, home_dir=home, project_dir=proj)

    results: list[dict[str, Any]] = []
    for label, dest in plan:
        exists = dest.exists() or dest.is_symlink()
        if exists and not force:
            results.append(
                {
                    "host": label,
                    "destination": str(dest),
                    "action": "skipped_exists",
                    "note": "Already exists; re-run with --force to replace.",
                }
            )
            continue

        action = f"{'dry_run_' if dry_run else ''}{'symlink' if mode == 'symlink' else 'copy'}"
        if not dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            if exists:
                _remove_existing(dest)
            if mode == "symlink":
                os.symlink(src, dest, target_is_directory=True)
            else:
                shutil.copytree(src, dest, ignore=IGNORE_PATTERNS)

        results.append(
            {
                "host": label,
                "destination": str(dest),
                "action": action,
                "source": str(src),
            }
        )
    return results


def uninstall_skill(
    targets: list[str],
    *,
    scope: str = "global",
    dry_run: bool = False,
    home_dir: Path | None = None,
    project_dir: Path | None = None,
) -> list[dict[str, Any]]:
    home = (home_dir or Path.home()).resolve()
    proj = (project_dir or Path.cwd()).resolve()
    plan = resolve_target_paths(targets, scope=scope, home_dir=home, project_dir=proj)

    results: list[dict[str, Any]] = []
    for label, dest in plan:
        exists = dest.exists() or dest.is_symlink()
        if not exists:
            results.append({"host": label, "destination": str(dest), "action": "not_installed"})
            continue

        action = "dry_run_remove" if dry_run else "removed"
        if not dry_run:
            _remove_existing(dest)
        results.append({"host": label, "destination": str(dest), "action": action})
    return results


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Install or uninstall the FigSmith Agent Skill across Antigravity, Codex, and Claude Code."
    )
    p.add_argument(
        "--target",
        "-t",
        action="append",
        choices=["antigravity", "codex", "claude", "all", "auto"],
        help="Target host(s). May be specified multiple times. Defaults to 'auto'.",
    )
    p.add_argument(
        "--scope",
        "-s",
        choices=["global", "project"],
        default="global",
        help="Install globally into user home or locally into project directory (default: global).",
    )
    p.add_argument(
        "--mode",
        "-m",
        choices=["copy", "symlink"],
        default="copy",
        help="Copy files (portable, default) or create symlink (dev mode).",
    )
    p.add_argument("--force", "-f", action="store_true", help="Overwrite existing figsmith installation.")
    p.add_argument("--uninstall", action="store_true", help="Remove figsmith from the selected target(s).")
    p.add_argument("--dry-run", action="store_true", help="Preview changes without touching the filesystem.")
    p.add_argument("--home", type=Path, default=None, help="Override user home directory.")
    p.add_argument("--project-dir", type=Path, default=None, help="Override project directory (for --scope project).")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    targets = args.target or ["auto"]

    if args.uninstall:
        results = uninstall_skill(
            targets,
            scope=args.scope,
            dry_run=args.dry_run,
            home_dir=args.home,
            project_dir=args.project_dir,
        )
    else:
        results = install_skill(
            targets,
            scope=args.scope,
            mode=args.mode,
            force=args.force,
            dry_run=args.dry_run,
            home_dir=args.home,
            project_dir=args.project_dir,
        )

    for item in results:
        note = f" ({item['note']})" if "note" in item else ""
        print(f"[{item['action']}] {item['host']:<20} -> {item['destination']}{note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
