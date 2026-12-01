"""Step 4 verification tests: cross-platform native PPTX exporter & OpenXML integrity."""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "figsmith" / "scripts"
TESTS_DIR = REPO_ROOT / "tests"
for p in (SCRIPTS_DIR, TESTS_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from render_preview import generate_preview  # noqa: E402
from scene_to_pptx import ASVG_NS, A_NS, SVG_EXT_URI, compile_scene_to_pptx  # noqa: E402
from test_svg_pipeline import make_sample_cv_scene  # noqa: E402


def test_pptx_native_shapes_text_runs_and_svg_blip(tmp_path: Path) -> None:
    scene = make_sample_cv_scene()

    # Add a simple solid pptNative straight arrow to verify native connector path too
    scene["nodes"].append(
        {
            "id": "native_arrow_2",
            "name": "Simple Native Connector",
            "type": "svg",
            "x": 670,
            "y": 175,
            "w": 150,
            "h": 30,
            "pptNative": True,
            "svg": (
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 150 30">'
                '<path d="M4 15 L136 15" stroke="#1B4F72" stroke-width="2.5" stroke-dasharray="5 3" fill="none"/>'
                '<polygon points="136,9 148,15 136,21" fill="#1B4F72"/>'
                "</svg>"
            ),
        }
    )

    # Also add a real local RGB image asset to verify image embedding
    rgb_file = tmp_path / "sample_rgb.png"
    Image.new("RGB", (120, 90), color=(46, 134, 171)).save(rgb_file, format="PNG")
    scene["assets"]["demo_rgb"] = {"role": "input_rgb", "path": str(rgb_file)}
    scene["nodes"].append(
        {
            "id": "img_demo",
            "name": "Demo Input RGB",
            "type": "image",
            "x": 960,
            "y": 265,
            "w": 100,
            "h": 75,
            "asset": "demo_rgb",
            "fit": "contain",
        }
    )

    pptx_path = tmp_path / "cv_detector.pptx"
    summary = compile_scene_to_pptx(scene, pptx_path, base_dir=tmp_path)

    assert pptx_path.exists() and pptx_path.stat().st_size > 10_000
    assert summary["native_shapes"] == 5
    assert summary["native_textboxes"] == 6
    assert summary["native_connectors"] == 1
    assert summary["svg_blip_vectors"] == 2  # pyramid + gradient arrow stay lossless svgBlip
    assert summary["raster_images"] == 1

    # Re-open with python-pptx to verify round-trip readability
    prs = Presentation(str(pptx_path))
    assert len(prs.slides) == 1
    slide = prs.slides[0]
    assert len(slide.shapes) == 15

    # Inspect raw OpenXML zip package to guarantee Microsoft Office SVG & text standards
    with zipfile.ZipFile(pptx_path, "r") as zf:
        names = zf.namelist()

        # 1. [Content_Types].xml must declare image/svg+xml
        ct_xml = zf.read("[Content_Types].xml").decode("utf-8")
        assert "image/svg+xml" in ct_xml

        # 2. True .svg vector parts exist under ppt/media/
        svg_parts = [n for n in names if n.startswith("ppt/media/") and n.endswith(".svg")]
        assert len(svg_parts) == 2, f"Expected 2 embedded SVG parts, found {svg_parts}"

        # 3. Slide XML contains proper asvg:svgBlip, noAutofit, custDash, gradFill, and baseline subscripts
        slide_xml = etree.fromstring(zf.read("ppt/slides/slide1.xml"))
        svg_blips = slide_xml.findall(f".//{{{ASVG_NS}}}svgBlip")
        assert len(svg_blips) == 2
        svg_exts = [el for el in slide_xml.findall(f".//{{{A_NS}}}ext") if el.get("uri") == SVG_EXT_URI]
        assert len(svg_exts) == 2

        no_autofits = slide_xml.findall(f".//{{{A_NS}}}noAutofit")
        assert len(no_autofits) == 6  # all 6 textboxes disable auto-shrinking

        cust_dashes = slide_xml.findall(f".//{{{A_NS}}}custDash")
        assert len(cust_dashes) >= 2  # dashed supervision box + dashed connector

        grad_fills = slide_xml.findall(f".//{{{A_NS}}}gradFill")
        assert len(grad_fills) == 1  # linear gradient on decoder zone

        sub_runs = [el for el in slide_xml.findall(f".//{{{A_NS}}}rPr") if el.get("baseline") == "-32000"]
        sup_runs = [el for el in slide_xml.findall(f".//{{{A_NS}}}rPr") if el.get("baseline") == "35000"]
        assert len(sub_runs) >= 6
        assert len(sup_runs) >= 1

        # 4. Slide relationships point to the embedded SVG files
        rels_xml = zf.read("ppt/slides/_rels/slide1.xml.rels").decode("utf-8")
        assert "figsmith_vec_0001.svg" in rels_xml
        assert "figsmith_vec_0002.svg" in rels_xml


def test_pptx_preview_graceful_fallback_or_libreoffice(tmp_path: Path) -> None:
    scene = make_sample_cv_scene()
    scene_file = tmp_path / "scene.json"
    scene_file.write_text(json.dumps(scene, indent=2), encoding="utf-8")

    pptx_path = tmp_path / "out.pptx"
    compile_scene_to_pptx(scene, pptx_path, base_dir=tmp_path)

    report = generate_preview(
        out_dir=tmp_path / "preview",
        scene_path=scene_file,
        pptx_path=pptx_path,
        scale=1.5,
    )
    assert report["qa_mode"] in ("libreoffice_native", "svg_proxy_only")
    assert Path(report["whole_png"]).exists()
