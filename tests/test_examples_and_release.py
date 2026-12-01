"""Step 6 release-gate tests: showcase examples, bilingual READMEs, and repo hygiene."""

from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

from lxml import etree

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "figsmith" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from scene_to_pptx import ASVG_NS, A_NS  # noqa: E402
from validate_scene import validate_scene_file  # noqa: E402

EXAMPLES = ["cv_query_detector", "ml_rlhf_protocol"]


def test_showcase_examples_strict_valid_and_deliverables_complete() -> None:
    for ex in EXAMPLES:
        ex_dir = REPO_ROOT / "examples" / ex
        scene_path = ex_dir / "scene.json"
        svg_path = ex_dir / "figure.svg"
        pptx_path = ex_dir / "figure.pptx"
        png_path = ex_dir / "preview.png"
        bp_path = ex_dir / "blueprint.md"

        for p in (scene_path, svg_path, pptx_path, png_path, bp_path):
            assert p.exists() and p.stat().st_size > 200, f"Missing/empty deliverable: {p}"

        # Strict validation: 0 errors AND 0 warnings
        report = validate_scene_file(scene_path)
        assert report.valid, f"{ex} validation errors: {report.errors}"
        assert len(report.warnings) == 0, f"{ex} validation warnings: {report.warnings}"

        # Verify PPTX OpenXML editability invariants
        with zipfile.ZipFile(pptx_path, "r") as zf:
            slide_xml = etree.fromstring(zf.read("ppt/slides/slide1.xml"))
            assert len(slide_xml.findall(f".//{{{ASVG_NS}}}svgBlip")) >= 1
            assert len(slide_xml.findall(f".//{{{A_NS}}}noAutofit")) >= 10
            assert "image/svg+xml" in zf.read("[Content_Types].xml").decode("utf-8")


def test_bilingual_readmes_links_and_images_exist() -> None:
    for readme_name in ("README.md", "README_CN.md"):
        readme_path = REPO_ROOT / readme_name
        assert readme_path.exists()
        text = readme_path.read_text(encoding="utf-8")
        links = re.findall(r"!?\[[^\]]*\]\(([^)]+)\)", text)
        assert len(links) >= 10
        for target in links:
            if target.startswith(("http://", "https://", "#")):
                continue
            resolved = (REPO_ROOT / target).resolve()
            assert resolved.exists(), f"Broken link in {readme_name}: {target}"


def test_repo_source_size_stays_lightweight() -> None:
    """Tracked repository files (excluding .venv, local-outputs, caches) must stay < 2 MB."""
    excluded_top = {".venv", "local-outputs", "local-inputs", ".cache", ".pytest_cache", "__pycache__", ".git"}
    total_bytes = 0
    for path in REPO_ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(REPO_ROOT).parts
        if any(part in excluded_top for part in rel_parts):
            continue
        total_bytes += path.stat().st_size

    assert total_bytes < 2 * 1024 * 1024, f"Repo source size too large: {total_bytes / 1024:.1f} KB"
