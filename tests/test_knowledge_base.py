"""Step 2 verification tests: workflows, style guides, registries, specs, and search_refs CLI."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "skills" / "figsmith"
SKILL_MD = SKILL_DIR / "SKILL.md"
MANIFEST_PATH = SKILL_DIR / "registries" / "manifest.json"
REGISTRY_SCHEMA_PATH = SKILL_DIR / "schemas" / "registry.schema.json"
SEARCH_SCRIPT = SKILL_DIR / "scripts" / "search_refs.py"


def test_all_relative_links_in_skill_md_exist() -> None:
    content = SKILL_MD.read_text(encoding="utf-8")
    links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", content)
    assert len(links) >= 7, "Expected workflow and schema links in SKILL.md"
    for target in links:
        if target.startswith(("http://", "https://", "#")):
            continue
        resolved = (SKILL_DIR / target).resolve()
        assert resolved.exists(), f"Broken link in SKILL.md: {target} -> {resolved}"


def test_all_registries_valid_unique_and_specs_complete() -> None:
    schema = json.loads(REGISTRY_SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    seen_ids: set[str] = set()
    total_entries = 0

    for reg_meta in manifest["registries"]:
        reg_path = SKILL_DIR / reg_meta["path"]
        style_guide_path = SKILL_DIR / reg_meta["style_guide"]
        assert reg_path.exists(), f"Missing registry: {reg_path}"
        assert style_guide_path.exists(), f"Missing style guide: {style_guide_path}"

        data = json.loads(reg_path.read_text(encoding="utf-8"))
        validator.validate(data)

        for entry in data["entries"]:
            total_entries += 1
            entry_id = entry["id"]
            assert entry_id not in seen_ids, f"Duplicate entry id: {entry_id}"
            seen_ids.add(entry_id)

            spec_path = SKILL_DIR / entry["spec_path"]
            assert spec_path.exists(), f"Missing spec file for {entry_id}: {spec_path}"
            spec_text = spec_path.read_text(encoding="utf-8")

            # Verify mandatory 4-dimension sections exist
            for heading in (
                "## 1. Functional Role",
                "## 2. Layout Skeleton",
                "## 3. Color Palette & Typography",
                "## 4. Core Visual Primitives",
            ):
                assert heading in spec_text, f"{spec_path.name} missing section: {heading}"

            # Keep each spec token-frugal (concise visual gene card)
            word_count = len(spec_text.split())
            assert 120 <= word_count <= 450, (
                f"{spec_path.name} word count {word_count} outside concise budget [120, 450]"
            )

    assert total_entries == 42, f"Expected 42 built-in CV+ML specs (12 starter + 30 CVF 2025), got {total_entries}"


def run_search(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SEARCH_SCRIPT), *args],
        capture_output=True,
        text=True,
        check=True,
    )


def test_search_cli_cv_detection_top_hit() -> None:
    proc = run_search("--domain", "cv", "--query", "object detector query pyramid", "--format", "json")
    hits = json.loads(proc.stdout)
    assert len(hits) >= 1
    assert hits[0]["id"] in ("cvf_det_001", "cvf25_det_01")
    assert hits[0]["spec_path"].startswith("specs/cvf")

    # Also verify new CVF 2025 SAM/segmentation gene cards are directly discoverable
    proc_seg = run_search("--source", "cvf_2025", "--query", "sam volumetric medical mask decoder", "--format", "json")
    seg_hits = json.loads(proc_seg.stdout)
    assert len(seg_hits) >= 1
    assert seg_hits[0]["id"] == "cvf25_seg_13"


def test_search_cli_ml_rlhf_top_hit() -> None:
    proc = run_search("--domain", "ml", "--role", "training_protocol", "--query", "rlhf alignment sft", "--format", "json")
    hits = json.loads(proc.stdout)
    assert len(hits) >= 1
    assert hits[0]["id"] == "nips_train_002"


def test_search_cli_diffusion_and_single_column_filter() -> None:
    proc = run_search("--query", "diffusion denoising flow matching", "--format", "json")
    hits = json.loads(proc.stdout)
    assert hits[0]["id"] == "nips_diff_003"

    proc_single = run_search("--column-fit", "single", "--format", "json")
    single_hits = json.loads(proc_single.stdout)
    assert len(single_hits) >= 1
    assert all(h["column_fit"] == "single" for h in single_hits)
    assert single_hits[0]["id"] == "cvf_mod_005"


def test_search_cli_table_output_stays_compact() -> None:
    proc = run_search("--domain", "cv", "--top", "5")
    out = proc.stdout
    assert "| ID |" in out
    assert "specs/cvf" in out
    # Token budget guard: compact table output well under 2000 chars (~500 tokens)
    assert len(out) < 2000

    # Empty query no-match graceful message
    proc_none = run_search("--venue", "NONEXISTENT")
    assert "No matching reference specs found" in proc_none.stdout
