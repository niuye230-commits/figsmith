#!/usr/bin/env python3
"""Zero-dependency cross-platform installer for the FigSmith + FigBricks Agent Skill Suite.

Supports Antigravity, OpenAI Codex CLI, and Claude Code at either global
(user-level) or project (workspace-level) scope, with copy or symlink mode,
dry-run previews, and clean uninstallation.

CLI default installs BOTH `figsmith` (studio orchestrator) and `figbricks`
(reusable 2-tier SVG module library & assembler). Use `--without-bricks` or
`--skill <name>` to customize.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path
from typing import Any

SKILL_NAME = "figsmith"
SUITE_SKILLS = ["figsmith", "figbricks"]
REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = REPO_ROOT / "skills"
SKILL_SOURCE = SKILLS_ROOT / SKILL_NAME

IGNORE_PATTERNS = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".DS_Store", "Thumbs.db", "config.json")


def resolve_target_paths(
    targets: list[str],
    *,
    scope: str,
    home_dir: Path,
    project_dir: Path,
    skill_name: str = SKILL_NAME,
) -> list[tuple[str, Path]]:
    """Return deduplicated list of (label, destination_skill_dir) pairs."""
    mapping_global: dict[str, Path] = {
        "antigravity": home_dir / ".gemini" / "config" / "skills" / skill_name,
        "codex": home_dir / ".codex" / "skills" / skill_name,
        "claude": home_dir / ".claude" / "skills" / skill_name,
    }
    # Antigravity & Codex both discover project-level `.agents/skills/` natively
    mapping_project: dict[str, Path] = {
        "antigravity": project_dir / ".agents" / "skills" / skill_name,
        "codex": project_dir / ".agents" / "skills" / skill_name,
        "claude": project_dir / ".claude" / "skills" / skill_name,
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
            expanded = ["antigravity", "codex", "claude"]
    else:
        for t in targets:
            if t not in selected_map:
                raise ValueError(f"Unknown target host: {t}")
            if t not in expanded:
                expanded.append(t)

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
    skill_name: str = SKILL_NAME,
) -> list[dict[str, Any]]:
    src = (source_dir or (SKILLS_ROOT / skill_name)).resolve()
    if not (src / "SKILL.md").exists():
        raise FileNotFoundError(f"Valid skill source not found at {src}")

    home = (home_dir or Path.home()).resolve()
    proj = (project_dir or Path.cwd()).resolve()
    plan = resolve_target_paths(
        targets, scope=scope, home_dir=home, project_dir=proj, skill_name=skill_name
    )

    results: list[dict[str, Any]] = []
    for label, dest in plan:
        exists = dest.exists() or dest.is_symlink()
        if exists and not force:
            results.append(
                {
                    "skill": skill_name,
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
                "skill": skill_name,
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
    skill_name: str = SKILL_NAME,
) -> list[dict[str, Any]]:
    home = (home_dir or Path.home()).resolve()
    proj = (project_dir or Path.cwd()).resolve()
    plan = resolve_target_paths(
        targets, scope=scope, home_dir=home, project_dir=proj, skill_name=skill_name
    )

    results: list[dict[str, Any]] = []
    for label, dest in plan:
        exists = dest.exists() or dest.is_symlink()
        if not exists:
            results.append({"skill": skill_name, "host": label, "destination": str(dest), "action": "not_installed"})
            continue

        action = "dry_run_remove" if dry_run else "removed"
        if not dry_run:
            _remove_existing(dest)
        results.append({"skill": skill_name, "host": label, "destination": str(dest), "action": action})
    return results


def install_suite(
    targets: list[str],
    *,
    skills: list[str] | None = None,
    scope: str = "global",
    mode: str = "copy",
    force: bool = False,
    dry_run: bool = False,
    home_dir: Path | None = None,
    project_dir: Path | None = None,
) -> list[dict[str, Any]]:
    """Install the full FigSmith + FigBricks skill suite together."""
    selected = skills or list(SUITE_SKILLS)
    all_results: list[dict[str, Any]] = []
    for sname in selected:
        all_results.extend(
            install_skill(
                targets,
                scope=scope,
                mode=mode,
                force=force,
                dry_run=dry_run,
                home_dir=home_dir,
                project_dir=project_dir,
                skill_name=sname,
            )
        )
    return all_results


def uninstall_suite(
    targets: list[str],
    *,
    skills: list[str] | None = None,
    scope: str = "global",
    dry_run: bool = False,
    home_dir: Path | None = None,
    project_dir: Path | None = None,
) -> list[dict[str, Any]]:
    selected = skills or list(SUITE_SKILLS)
    all_results: list[dict[str, Any]] = []
    for sname in selected:
        all_results.extend(
            uninstall_skill(
                targets,
                scope=scope,
                dry_run=dry_run,
                home_dir=home_dir,
                project_dir=project_dir,
                skill_name=sname,
            )
        )
    return all_results


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Install or uninstall the FigSmith + FigBricks Agent Skill Suite across Antigravity, Codex, and Claude Code."
    )
    p.add_argument(
        "--target",
        "-t",
        action="append",
        choices=["antigravity", "codex", "claude", "all", "auto"],
        help="Target host(s). May be specified multiple times. Defaults to 'auto'.",
    )
    p.add_argument(
        "--skill",
        action="append",
        choices=SUITE_SKILLS,
        help="Install specific skill(s) only. Defaults to installing BOTH figsmith and figbricks together.",
    )
    p.add_argument(
        "--without-bricks",
        action="store_true",
        help="Install only figsmith (skip companion figbricks skill).",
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
    p.add_argument("--force", "-f", action="store_true", help="Overwrite existing installation.")
    p.add_argument("--uninstall", action="store_true", help="Remove selected skill(s) from target host(s).")
    p.add_argument("--dry-run", action="store_true", help="Preview changes without touching the filesystem.")
    p.add_argument("--home", type=Path, default=None, help="Override user home directory.")
    p.add_argument("--project-dir", type=Path, default=None, help="Override project directory (for --scope project).")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    targets = args.target or ["auto"]
    if args.skill:
        skills = args.skill
    elif args.without_bricks:
        skills = ["figsmith"]
    else:
        skills = list(SUITE_SKILLS)

    if args.uninstall:
        results = uninstall_suite(
            targets,
            skills=skills,
            scope=args.scope,
            dry_run=args.dry_run,
            home_dir=args.home,
            project_dir=args.project_dir,
        )
    else:
        results = install_suite(
            targets,
            skills=skills,
            scope=args.scope,
            mode=args.mode,
            force=args.force,
            dry_run=args.dry_run,
            home_dir=args.home,
            project_dir=args.project_dir,
        )

    for item in results:
        note = f" ({item['note']})" if "note" in item else ""
        print(f"[{item['action']}] {item['skill']:<10} | {item['host']:<20} -> {item['destination']}{note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
