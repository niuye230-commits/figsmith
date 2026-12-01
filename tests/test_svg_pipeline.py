"""Step 3 verification tests: validate_scene, scene_to_svg, render_preview, crop_regions."""

from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "figsmith" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from crop_regions import crop_regions  # noqa: E402
from render_preview import generate_preview  # noqa: E402
from scene_to_svg import compile_scene_to_svg  # noqa: E402
from validate_scene import validate_scene_dict  # noqa: E402


def make_sample_cv_scene() -> dict:
    """Realistic mini CVPR query-detector scene exercising all Step 3 features."""
    return {
        "version": 1,
        "projectId": "step3_cv_smoke",
        "name": "Query Detector Smoke Test",
        "width": 1200,
        "height": 540,
        "background": "#ffffff",
        "typographyPolicy": {"minEditorFontSize": 16, "defaultFamily": "Arial", "preset": "cvpr_sans"},
        "panelBounds": {
            "inference_backbone": [30, 30, 740, 320],
            "novel_decoder": [790, 30, 380, 320],
            "supervision": [30, 375, 1140, 135],
        },
        "assets": {},
        "nodes": [
            # Stage containers
            {
                "id": "zone_infer",
                "name": "Inference Zone",
                "type": "rect",
                "panel": "inference_backbone",
                "x": 30,
                "y": 30,
                "w": 740,
                "h": 320,
                "fill": "#F8FAFC",
                "stroke": "#CBD5E1",
                "r": 12,
                "sw": 1.5,
            },
            {
                "id": "zone_decoder",
                "name": "Proposed Decoder Zone",
                "type": "rect",
                "panel": "novel_decoder",
                "x": 790,
                "y": 30,
                "w": 380,
                "h": 320,
                "fill": {
                    "type": "linear",
                    "direction": "vertical",
                    "stops": [
                        {"offset": 0, "color": "#FFF5F0"},
                        {"offset": 1, "color": "#FFFFFF"},
                    ],
                },
                "stroke": "#D95D39",
                "r": 12,
                "sw": 2,
            },
            {
                "id": "zone_loss",
                "name": "Training-Only Supervision Zone",
                "type": "rect",
                "panel": "supervision",
                "x": 30,
                "y": 375,
                "w": 1140,
                "h": 135,
                "fill": "#FFFBEB",
                "stroke": "#D97706",
                "r": 12,
                "sw": 1.8,
                "dash": "6 4",
            },
            # Stage headers
            {
                "id": "hdr_infer",
                "name": "Stage 1 Header",
                "type": "text",
                "x": 50,
                "y": 46,
                "w": 360,
                "h": 32,
                "text": "(a) Multi-Scale Backbone",
                "size": 20,
                "family": "Arial",
                "weight": "Bold",
                "color": "#1B4F72",
                "align": "left",
            },
            {
                "id": "hdr_dec",
                "name": "Stage 2 Header",
                "type": "text",
                "x": 810,
                "y": 46,
                "w": 340,
                "h": 32,
                "text": "(b) Sparse Query Decoder (Ours)",
                "size": 20,
                "family": "Arial",
                "weight": "Bold",
                "color": "#D95D39",
                "align": "left",
            },
            {
                "id": "hdr_loss",
                "name": "Supervision Header",
                "type": "text",
                "x": 50,
                "y": 390,
                "w": 420,
                "h": 30,
                "text": "Training-Only Bipartite Supervision",
                "size": 18,
                "family": "Arial",
                "weight": "Bold",
                "color": "#B45309",
                "align": "left",
            },
            # Module cards
            {
                "id": "card_enc",
                "name": "Backbone Card",
                "type": "rect",
                "x": 70,
                "y": 130,
                "w": 220,
                "h": 120,
                "fill": "#E0F2FE",
                "stroke": "#1B4F72",
                "r": 10,
                "sw": 2,
            },
            {
                "id": "txt_enc",
                "name": "Backbone Text",
                "type": "text",
                "x": 80,
                "y": 145,
                "w": 200,
                "h": 90,
                "text": "Image Backbone\nH/8 x W/8 x C",
                "size": 18,
                "family": "Arial",
                "weight": "Bold",
                "color": "#0F172A",
                "align": "center",
                "runs": [
                    {"start": 15, "length": 13, "weight": "Regular", "size": 16, "color": "#475569"},
                ],
            },
            # Two inline SVGs sharing identical internal gradient id="g1" to test ID isolation
            {
                "id": "svg_pyramid",
                "name": "Feature Pyramid Graphic",
                "type": "svg",
                "x": 420,
                "y": 115,
                "w": 240,
                "h": 150,
                "svg": (
                    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 150">'
                    '<defs><linearGradient id="g1" x1="0" y1="0" x2="1" y2="1">'
                    '<stop offset="0%" stop-color="#2E86AB"/><stop offset="100%" stop-color="#1B4F72"/>'
                    "</linearGradient></defs>"
                    '<rect x="10" y="15" width="70" height="120" rx="6" fill="url(#g1)" opacity="0.9"/>'
                    '<rect x="95" y="35" width="60" height="80" rx="6" fill="url(#g1)" opacity="0.75"/>'
                    '<rect x="170" y="52" width="50" height="46" rx="6" fill="url(#g1)" opacity="0.6"/>'
                    "</svg>"
                ),
            },
            {
                "id": "svg_arrow_1",
                "name": "Arrow Enc to FPN",
                "type": "svg",
                "x": 295,
                "y": 175,
                "w": 115,
                "h": 30,
                "pptNative": True,
                "svg": (
                    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 115 30">'
                    '<defs><linearGradient id="g1" gradientUnits="userSpaceOnUse" x1="4" y1="15" x2="98" y2="15">'
                    '<stop offset="0%" stop-color="#1B4F72"/><stop offset="100%" stop-color="#D95D39"/>'
                    "</linearGradient></defs>"
                    '<path d="M4 15 L98 15" stroke="url(#g1)" stroke-width="3" fill="none"/>'
                    '<polygon points="98,8 112,15 98,22" fill="#D95D39"/>'
                    "</svg>"
                ),
            },
            # Decoder card
            {
                "id": "card_dec",
                "name": "Decoder Card",
                "type": "rect",
                "x": 830,
                "y": 130,
                "w": 300,
                "h": 120,
                "fill": "#FFFFFF",
                "stroke": "#D95D39",
                "r": 10,
                "sw": 2.2,
            },
            {
                "id": "txt_dec",
                "name": "Decoder Text",
                "type": "text",
                "x": 845,
                "y": 145,
                "w": 270,
                "h": 90,
                "text": "Cross-Scale Attention\nQueries Q0..QN",
                "size": 18,
                "family": "Arial",
                "weight": "Bold",
                "color": "#9A3412",
                "align": "center",
                "runs": [
                    {"start": 22, "length": 14, "weight": "Regular", "size": 16, "color": "#475569"},
                    {"start": 31, "length": 1, "baseline": -0.32, "size": 12, "color": "#475569"},
                    {"start": 35, "length": 1, "baseline": -0.32, "size": 12, "color": "#475569"},
                ],
            },
            # Loss formula with subscript + superscript runs
            {
                "id": "txt_loss_eq",
                "name": "Total Loss Equation",
                "type": "text",
                "x": 380,
                "y": 430,
                "w": 500,
                "h": 54,
                "text": "Ltotal = Lcls + lambda1 Lbox + L2reg",
                "size": 20,
                "family": "Arial",
                "weight": "Bold",
                "color": "#1E293B",
                "align": "center",
                "runs": [
                    {"start": 1, "length": 5, "baseline": -0.32, "size": 13},
                    {"start": 10, "length": 3, "baseline": -0.32, "size": 13},
                    {"start": 22, "length": 1, "baseline": -0.32, "size": 13},
                    {"start": 25, "length": 3, "baseline": -0.32, "size": 13},
                    {"start": 32, "length": 1, "baseline": 0.35, "size": 13},
                    {"start": 33, "length": 3, "baseline": -0.32, "size": 13},
                ],
            },
        ],
        "visualFeatures": [{"kind": "linear_gradient", "nodeIds": ["zone_decoder"]}],
        "uncertainties": [],
    }


def test_validate_scene_passes_and_catches_errors() -> None:
    scene = make_sample_cv_scene()
    report = validate_scene_dict(scene)
    assert report.valid, f"Unexpected errors: {report.errors}"
    assert report.stats["rect"] == 5
    assert report.stats["text"] == 6
    assert report.stats["svg"] == 2

    # Duplicate ID rejected
    dup = json.loads(json.dumps(scene))
    dup["nodes"][1]["id"] = dup["nodes"][0]["id"]
    r_dup = validate_scene_dict(dup)
    assert not r_dup.valid
    assert any(i.code == "DUPLICATE_NODE_ID" for i in r_dup.errors)

    # Disallowed <script> and <text> inside inline SVG rejected
    bad_svg = json.loads(json.dumps(scene))
    bad_svg["nodes"].append(
        {
            "id": "bad_vec",
            "name": "Unsafe SVG",
            "type": "svg",
            "x": 10,
            "y": 10,
            "w": 50,
            "h": 50,
            "svg": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 50 50"><script>alert(1)</script><text>hi</text></svg>',
        }
    )
    r_svg = validate_scene_dict(bad_svg)
    assert not r_svg.valid
    assert any(i.code == "SVG_FORBIDDEN_TAG" for i in r_svg.errors)

    # Overflowing text triggers warning
    tight = json.loads(json.dumps(scene))
    tight["nodes"].append(
        {
            "id": "overflow_lbl",
            "name": "Overflow Test",
            "type": "text",
            "x": 10,
            "y": 10,
            "w": 60,
            "h": 30,
            "text": "ExtremelyLongScientificModuleTitleWithoutBreaks",
            "size": 20,
        }
    )
    r_ov = validate_scene_dict(tight)
    assert any(i.code == "TEXT_WIDTH_OVERFLOW" for i in r_ov.warnings)


def test_scene_to_svg_namespacing_and_rich_runs() -> None:
    scene = make_sample_cv_scene()
    svg_text = compile_scene_to_svg(scene)
    root = ET.fromstring(svg_text)
    assert root.attrib["viewBox"] == "0 0 1200 540"

    # Both inline SVGs originally used id="g1" -> must be isolated into distinct IDs
    grad_ids = [el.attrib["id"] for el in root.iter() if el.tag.endswith("linearGradient") and "id" in el.attrib]
    assert len(grad_ids) == 3, f"Expected 3 unique gradients (1 rect + 2 svg), got {grad_ids}"
    assert len(set(grad_ids)) == 3, f"Duplicate gradient IDs detected: {grad_ids}"

    # Rich subscript/superscript runs must produce multiple <tspan> elements
    tspans = [el for el in root.iter() if el.tag.endswith("tspan")]
    assert len(tspans) >= 8


def test_end_to_end_render_preview_and_crop_regions(tmp_path: Path) -> None:
    scene = make_sample_cv_scene()
    scene_file = tmp_path / "scene.json"
    scene_file.write_text(json.dumps(scene, indent=2), encoding="utf-8")

    preview_dir = tmp_path / "preview"
    report = generate_preview(out_dir=preview_dir, scene_path=scene_file, scale=1.5)
    assert report["qa_mode"] == "svg_direct"
    whole_png = Path(report["whole_png"])
    assert whole_png.exists() and whole_png.stat().st_size > 5000

    with Image.open(whole_png) as im:
        assert im.size == (1800, 810)
        # Ensure image is not blank white
        extrema = im.convert("RGB").getextrema()
        assert any(lo < 240 for lo, _ in extrema)

    crops_dir = preview_dir / "crops"
    manifest = crop_regions(whole_png, crops_dir, scene=scene, min_width=900)
    assert len(manifest["crops"]) == 3
    for item in manifest["crops"]:
        p = Path(item["path"])
        assert p.exists() and p.stat().st_size > 2000
        assert item["pixel_size"][0] >= 900
