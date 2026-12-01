"""Step 5 verification tests: multi-host installer sandbox & Figma interop contract."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
INSTALLER_PATH = REPO_ROOT / "installers" / "install.py"
TESTS_DIR = REPO_ROOT / "tests"
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))
if str(REPO_ROOT / "installers") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "installers"))

from install import install_skill, uninstall_skill  # noqa: E402
from test_svg_pipeline import make_sample_cv_scene  # noqa: E402


def test_installer_global_all_hosts_copy_and_installed_scripts_work(tmp_path: Path) -> None:
    fake_home = tmp_path / "home"
    # Pre-create an unrelated sibling skill to verify installer never touches siblings
    sibling = fake_home / ".claude" / "skills" / "other-skill"
    sibling.mkdir(parents=True)
    (sibling / "SKILL.md").write_text("# unrelated\n", encoding="utf-8")

    # Dry-run first must leave filesystem untouched
    dry = install_skill(["all"], scope="global", mode="copy", dry_run=True, home_dir=fake_home)
    assert len(dry) == 3
    assert all(r["action"] == "dry_run_copy" for r in dry)
    assert not (fake_home / ".claude" / "skills" / "figsmith").exists()

    # Real install to all 3 hosts
    res = install_skill(["all"], scope="global", mode="copy", home_dir=fake_home)
    assert len(res) == 3
    assert all(r["action"] == "copy" for r in res)

    expected_dirs = [
        fake_home / ".gemini" / "config" / "skills" / "figsmith",
        fake_home / ".codex" / "skills" / "figsmith",
        fake_home / ".claude" / "skills" / "figsmith",
    ]
    for d in expected_dirs:
        assert (d / "SKILL.md").exists()
        assert (d / "workflows" / "03-blueprint.md").exists()
        assert (d / "registries" / "manifest.json").exists()
        assert (d / "scripts" / "search_refs.py").exists()

    # Sibling skill untouched
    assert (sibling / "SKILL.md").exists()

    # Re-installing without --force skips cleanly
    skipped = install_skill(["all"], scope="global", mode="copy", force=False, home_dir=fake_home)
    assert all(r["action"] == "skipped_exists" for r in skipped)

    # Installed copy works independently from an unrelated working directory
    installed_search = expected_dirs[2] / "scripts" / "search_refs.py"
    proc = subprocess.run(
        [sys.executable, str(installed_search), "--domain", "cv", "--query", "detector", "--format", "json"],
        cwd=str(tmp_path),
        capture_output=True,
        text=True,
        check=True,
    )
    hits = json.loads(proc.stdout)
    assert len(hits) >= 1
    assert "det" in hits[0]["id"]
    assert hits[0]["spec_path"].startswith("specs/cvf")

    # Clean uninstall removes only figsmith and keeps sibling intact
    rem = uninstall_skill(["all"], scope="global", home_dir=fake_home)
    assert all(r["action"] == "removed" for r in rem)
    for d in expected_dirs:
        assert not d.exists()
    assert (sibling / "SKILL.md").exists()


def test_installer_project_scope_deduplicates_agents_dir_and_supports_symlink(tmp_path: Path) -> None:
    fake_home = tmp_path / "home"
    fake_proj = tmp_path / "my_paper_repo"
    fake_proj.mkdir()

    # Project scope shares .agents/skills/ between Antigravity and Codex -> 2 unique targets
    res = install_skill(
        ["all"],
        scope="project",
        mode="symlink",
        home_dir=fake_home,
        project_dir=fake_proj,
    )
    assert len(res) == 2
    hosts = {r["host"] for r in res}
    assert hosts == {"antigravity+codex", "claude"}

    agents_link = fake_proj / ".agents" / "skills" / "figsmith"
    claude_link = fake_proj / ".claude" / "skills" / "figsmith"
    assert agents_link.is_symlink() and (agents_link / "SKILL.md").exists()
    assert claude_link.is_symlink() and (claude_link / "SKILL.md").exists()

    rem = uninstall_skill(["all"], scope="project", home_dir=fake_home, project_dir=fake_proj)
    assert all(r["action"] == "removed" for r in rem)
    assert not agents_link.exists() and not agents_link.is_symlink()
    assert not claude_link.exists() and not claude_link.is_symlink()


def test_installer_auto_detects_present_hosts(tmp_path: Path) -> None:
    fake_home = tmp_path / "home"
    (fake_home / ".claude").mkdir(parents=True)
    res = install_skill(["auto"], scope="global", mode="copy", home_dir=fake_home)
    assert len(res) == 1
    assert res[0]["host"] == "claude"


def test_figma_pftf_v1_contract_interoperability(tmp_path: Path) -> None:
    """Verify figsmith scene.json conforms strictly to paper-figure-to-figma v1 contract."""
    scene = make_sample_cv_scene()

    # Core v1 invariants expected by paper-figure-to-figma
    assert scene["version"] == 1
    assert isinstance(scene["projectId"], str) and scene["projectId"]
    assert scene["width"] > 0 and scene["height"] > 0
    for node in scene["nodes"]:
        assert node["type"] in ("rect", "text", "svg", "image")
        assert node["w"] > 0 and node["h"] > 0
        if node["type"] == "svg":
            assert "viewBox=" in node["svg"]
            for forbidden in ("<text", "<image", "<script", "<foreignObject", "<use"):
                assert forbidden not in node["svg"]

    # Optional live interop test when paper-figure-to-figma is installed on the developer machine
    pftf_tools = Path.home() / ".gemini" / "config" / "skills" / "paper-figure-to-figma" / "runtime" / "tools"
    bundle_script = pftf_tools / "bundle_figma.py"
    pftf_svg_script = pftf_tools / "scene_to_svg.py"
    if not (bundle_script.exists() and pftf_svg_script.exists()):
        pytest.skip("Optional companion skill paper-figure-to-figma not installed in this environment")

    scene_path = tmp_path / "scene.json"
    scene_path.write_text(json.dumps(scene, indent=2), encoding="utf-8")

    # 1. Verify paper-figure-to-figma's own scene_to_svg.py accepts our scene.json cleanly
    pftf_svg_out = tmp_path / "pftf_preview.svg"
    subprocess.run(
        [sys.executable, str(pftf_svg_script), str(scene_path), str(pftf_svg_out)],
        check=True,
        capture_output=True,
        text=True,
    )
    assert pftf_svg_out.exists() and pftf_svg_out.stat().st_size > 1000

    # 2. Verify paper-figure-to-figma's bundle_figma.py compiles our scene.json into valid Figma JS
    figma_js_out = tmp_path / "figma_bundle.js"
    subprocess.run(
        [sys.executable, str(bundle_script), str(scene_path), str(figma_js_out)],
        check=True,
        capture_output=True,
        text=True,
    )
    assert figma_js_out.exists()
    js_text = figma_js_out.read_text(encoding="utf-8")
    assert "step3_cv_smoke" in js_text
    assert "Cross-Scale Attention" in js_text
