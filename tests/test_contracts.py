"""Step 1 contract tests: SKILL.md cross-host compliance & JSON Schema validation."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator, ValidationError

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "skills" / "figsmith"
SKILL_MD = SKILL_DIR / "SKILL.md"
SCENE_SCHEMA_PATH = SKILL_DIR / "schemas" / "scene.v1.schema.json"
REGISTRY_SCHEMA_PATH = SKILL_DIR / "schemas" / "registry.schema.json"

ALLOWED_STANDARD_FRONTMATTER_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
HOST_PRIVATE_KEYS = {
    "disable-model-invocation",
    "when_to_use",
    "paths",
    "context",
}


def parse_frontmatter(md_path: Path) -> tuple[dict, str]:
    text = md_path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter delimiter"
    parts = text.split("---\n", 2)
    assert len(parts) == 3, "SKILL.md frontmatter must be closed with ---"
    fm = yaml.safe_load(parts[1])
    assert isinstance(fm, dict), "Frontmatter must parse to a mapping"
    return fm, parts[2]


def test_skill_frontmatter_cross_host_compliance() -> None:
    fm, body = parse_frontmatter(SKILL_MD)

    # Required fields
    assert "name" in fm and "description" in fm
    name = fm["name"]
    desc = fm["description"]

    # agentskills.io & Claude Code / Codex / Antigravity naming rules
    assert name == SKILL_DIR.name, "Frontmatter name must match parent directory name"
    assert len(name) <= 64
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name), f"Invalid skill name: {name}"

    # Description bounds
    assert isinstance(desc, str) and len(desc.strip()) > 20
    assert len(desc) <= 1024, f"Description exceeds 1024 chars: {len(desc)}"

    # Cross-platform safety: no host-private fields in main SKILL.md
    keys = set(fm.keys())
    assert keys.issubset(ALLOWED_STANDARD_FRONTMATTER_KEYS), (
        f"Non-standard frontmatter keys found: {keys - ALLOWED_STANDARD_FRONTMATTER_KEYS}"
    )
    assert keys.isdisjoint(HOST_PRIVATE_KEYS)

    # Progressive disclosure discipline
    line_count = len(SKILL_MD.read_text(encoding="utf-8").splitlines())
    assert line_count <= 200, f"SKILL.md too long ({line_count} lines); move detail to workflows/"
    assert "workflows/" in body


def test_gitignore_blocks_cached_figures() -> None:
    gitignore = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    for required_pattern in (".cache/", "local-inputs/", "local-outputs/"):
        assert required_pattern in gitignore


def test_scene_schema_valid_and_pftf_compatible() -> None:
    schema = json.loads(SCENE_SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)

    sample_scene = {
        "version": 1,
        "projectId": "cvpr_det_demo_01",
        "name": "Dual-Branch Detector Overview",
        "width": 1600,
        "height": 760,
        "background": "#ffffff",
        "referenceSize": {"width": 1600, "height": 760},
        "typographyPolicy": {"minEditorFontSize": 16, "defaultFamily": "Arial", "preset": "cvpr_sans"},
        "ppt": {"pointsPerUnit": 0.75, "minFontSize": 12},
        "panelBounds": {"encoder": [40, 40, 720, 680]},
        "assets": {"rgb_in": {"role": "input_rgb", "path": "local-inputs/sample.png"}},
        "nodes": [
            {
                "id": "bg_stage1",
                "name": "Stage 1 Container",
                "type": "rect",
                "panel": "encoder",
                "x": 40,
                "y": 40,
                "w": 720,
                "h": 680,
                "fill": {
                    "type": "linear",
                    "direction": "vertical",
                    "stops": [
                        {"offset": 0, "color": "#F0F6FC"},
                        {"offset": 1, "color": "#FFFFFF"},
                    ],
                },
                "stroke": "#1B4F72",
                "r": 12,
                "sw": 2,
                "dash": "6 4",
            },
            {
                "id": "lbl_loss",
                "name": "Regression Loss Label",
                "type": "text",
                "x": 120,
                "y": 100,
                "w": 220,
                "h": 40,
                "text": "L_reg + L_cls",
                "size": 18,
                "family": "Arial",
                "weight": "Bold",
                "color": "#1E293B",
                "align": "center",
                "runs": [
                    {"start": 1, "length": 4, "baseline": -0.35, "size": 13},
                    {"start": 9, "length": 4, "baseline": -0.35, "size": 13},
                ],
            },
            {
                "id": "arrow_1",
                "name": "Forward Flow Arrow",
                "type": "svg",
                "x": 360,
                "y": 110,
                "w": 100,
                "h": 24,
                "pptNative": True,
                "svg": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 24"><path d="M2 12 L88 12" stroke="#1B4F72" stroke-width="2.5" fill="none"/><polygon points="88,6 98,12 88,18" fill="#1B4F72"/></svg>',
            },
            {
                "id": "img_input",
                "name": "Input RGB Image",
                "type": "image",
                "x": 60,
                "y": 200,
                "w": 160,
                "h": 120,
                "asset": "rgb_in",
            },
        ],
        "visualFeatures": [{"kind": "linear_gradient", "nodeIds": ["bg_stage1"]}],
        "uncertainties": [],
        "metadata": {"venue": "CVPR", "columnFit": "double", "physicalWidthMm": 174},
    }
    validator.validate(sample_scene)

    # Invalid cases must fail
    bad_scene = dict(sample_scene, version=2)
    with pytest.raises(ValidationError):
        validator.validate(bad_scene)

    bad_node_scene = dict(
        sample_scene,
        nodes=[{"id": "n1", "name": "zero", "type": "rect", "x": 0, "y": 0, "w": 0, "h": 10}],
    )
    with pytest.raises(ValidationError):
        validator.validate(bad_node_scene)


def test_registry_schema_valid() -> None:
    schema = json.loads(REGISTRY_SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)

    sample_registry = {
        "schema_version": "1.0",
        "source_id": "cvf",
        "entries": [
            {
                "id": "cvf_det_001",
                "title": "Two-Stage Query Detector Overview",
                "venue": "CVPR",
                "year": 2024,
                "domain": ["computer-vision", "object-detection"],
                "role": ["pipeline_overview"],
                "layout_skeleton": ["left-to-right", "two-tier-supervision"],
                "color_scheme": {
                    "style": "clean-academic-flat",
                    "primary": ["#1B4F72"],
                    "accent": ["#D95D39"],
                    "neutral": ["#F4F6F9"],
                },
                "primitives": ["3d-tensor-stack", "orthogonal-arrows"],
                "spec_path": "specs/cvf_det_001.md",
                "column_fit": "double",
                "remote": {
                    "provider": "arxiv",
                    "arxiv_id": "2401.00001",
                    "license_note": "Copyright retained by original authors.",
                },
            }
        ],
    }
    validator.validate(sample_registry)

    # Bad role enum must fail
    bad_reg = json.loads(json.dumps(sample_registry))
    bad_reg["entries"][0]["role"] = ["unknown_role"]
    with pytest.raises(ValidationError):
        validator.validate(bad_reg)
