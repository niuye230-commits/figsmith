"""End-to-end integration tests for the unified FigSmith + FigBricks Multi-Skill Suite."""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

from lxml import etree

REPO_ROOT = Path(__file__).resolve().parent.parent
FIGSMITH_SCRIPTS = REPO_ROOT / "skills" / "figsmith" / "scripts"
FIGBRICKS_ROOT = REPO_ROOT / "skills" / "figbricks"
FIGBRICKS_SCRIPTS = FIGBRICKS_ROOT / "scripts"
FIGBRICKS_LIB = FIGBRICKS_ROOT / "library"
INSTALLERS_DIR = REPO_ROOT / "installers"

for p in (FIGSMITH_SCRIPTS, FIGBRICKS_SCRIPTS, INSTALLERS_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from assemble_figure import compile_assembly  # noqa: E402
from assembly_to_scene import assembly_to_scene_v1  # noqa: E402
from common import load_registry, validate_svg_string  # noqa: E402
from install import install_suite, uninstall_suite  # noqa: E402
from register_brick import validate_brick_meta  # noqa: E402
from render_catalog import build_catalog_markdown, build_catalog_svg  # noqa: E402
from scene_to_pptx import A_NS, ASVG_NS, compile_scene_to_pptx  # noqa: E402
from search_bricks import rebuild_registry, search_bricks  # noqa: E402
from validate_scene import validate_scene_file  # noqa: E402


def test_builtin_figbricks_library_valid_and_complete() -> None:
    reg = load_registry(FIGBRICKS_LIB)
    assert len(reg["bricks"]) >= 46
    atoms = [b for b in reg["bricks"] if b["kind"] != "composite"]
    composites = [b for b in reg["bricks"] if b["kind"] == "composite"]
    assert len(atoms) >= 32
    assert len(composites) >= 14

    md = build_catalog_markdown(FIGBRICKS_LIB)
    assert "Layer 1" in md and "Layer 2" in md
    svg = build_catalog_svg(FIGBRICKS_LIB, cols=5)
    assert validate_svg_string(svg) == []


def test_user_overlay_library_merges_without_mutating_builtin(tmp_path: Path) -> None:
    user_lib = tmp_path / "user_bricks"
    (user_lib / "static").mkdir(parents=True)
    (user_lib / "composites").mkdir(parents=True)

    # 1. User harvests a new static atom (e.g., 2D camera frustum for 3DGS)
    (user_lib / "static" / "camera_frustum_2d.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        '<polygon points="4,16 28,5 28,27" fill="{{primary_light}}" stroke="{{primary}}" stroke-width="2" stroke-linejoin="round"/>'
        "</svg>\n",
        encoding="utf-8",
    )
    atom_meta = {
        "id": "camera_frustum_2d",
        "name": "2D Top-Down Camera Frustum",
        "kind": "static",
        "tier": "atom",
        "category": "science_device",
        "tags": ["camera", "frustum", "3dgs", "nerf"],
        "description": "Top-down 2D camera frustum wedge for 3DGS / NeRF view graphs.",
        "svgPath": "static/camera_frustum_2d.svg",
        "viewBox": [0, 0, 32, 32],
        "defaultSize": {"w": 28, "h": 28},
        "ports": {"left": [0.12, 0.5], "right": [0.88, 0.5], "top": [0.5, 0.15], "bottom": [0.5, 0.85]},
    }
    (user_lib / "static" / "camera_frustum_2d.meta.json").write_text(json.dumps(atom_meta, indent=2), encoding="utf-8")

    # 2. User creates a composite combining user atom + built-in `icon_dot`
    comp_meta = {
        "id": "view_node_pair",
        "name": "Camera Frustum + 3D Gaussian Pair",
        "kind": "composite",
        "tier": "composite",
        "category": "recipe",
        "tags": ["3dgs", "view", "gaussian"],
        "description": "User composite referencing both user atom and built-in icon_dot.",
        "defaultSize": {"w": 84, "h": 32},
        "ports": {"left": [0.05, 0.5], "right": [0.95, 0.5], "top": [0.5, 0.1], "bottom": [0.5, 0.9]},
        "recipe": {
            "bricks": [
                {"id": "cam", "brick": "camera_frustum_2d", "x": 2, "y": 2, "w": 28, "h": 28},
                {"id": "g", "brick": "icon_dot", "x": 58, "y": 7, "w": 18, "h": 18},
            ],
            "connectors": [{"id": "ray", "from": "cam.right", "to": "g.left", "route": "straight", "style": "dashed"}],
        },
    }
    (user_lib / "composites" / "view_node_pair.composite.json").write_text(
        json.dumps(comp_meta, indent=2), encoding="utf-8"
    )

    assert validate_brick_meta(atom_meta, FIGBRICKS_LIB, user_library_dir=user_lib) == []
    assert validate_brick_meta(comp_meta, FIGBRICKS_LIB, user_library_dir=user_lib) == []
    rebuild_registry(user_lib, origin="user")

    # Merged search finds both built-in and user overlay bricks
    hits = search_bricks(FIGBRICKS_LIB, user_library_dir=user_lib, query="frustum 3dgs")
    assert any(h["id"] == "camera_frustum_2d" and h["origin"] == "user" for h in hits)

    # Built-in library remains untouched
    assert not (FIGBRICKS_LIB / "static" / "camera_frustum_2d.svg").exists()


def test_figbricks_native_first_bridge_to_validated_scene_and_editable_pptx(tmp_path: Path) -> None:
    # Create a tiny valid RGB PNG for data_slot native image test
    from PIL import Image

    sample_rgb = tmp_path / "sample_input.png"
    Image.new("RGB", (64, 48), (45, 110, 185)).save(sample_rgb)

    spec = {
        "version": 1,
        "id": "e2e_suite_pipeline",
        "title": "End-to-End FigBricks -> FigSmith Native PPTX Test",
        "canvas": {"w": 960, "h": 420, "background": "#FFFFFF"},
        "theme": "cvpr_blue",
        "groups": [
            {"id": "stage1", "label": "Stage 1: Modular Encoding", "x": 20, "y": 20, "w": 920, "h": 380, "dashed": True}
        ],
        "bricks": [
            {"id": "inp", "brick": "data_slot", "x": 40, "y": 140, "w": 100, "h": 84, "params": {"imagePath": "sample_input.png"}},
            {
                "id": "enc",
                "brick": "rect_block",
                "x": 180,
                "y": 144,
                "w": 150,
                "h": 76,
                "params": {"title": "Vision Encoder", "subtitle": "ViT-B/16", "font_size": 16.0},
            },
            {
                "id": "vbar",
                "brick": "rect_block",
                "x": 366,
                "y": 112,
                "w": 42,
                "h": 140,
                "params": {"title": "Norm Layer", "orientation": "vertical_up", "font_size": 14.0},
            },
            {
                "id": "lora",
                "brick": "lora_bottleneck",
                "x": 448,
                "y": 142,
                "w": 124,
                "h": 80,
                "params": {"left_label": "A_inv", "right_label": "B_inv", "title": "LoRA"},
            },
            {"id": "tens", "brick": "tensor_stack_3d", "x": 616, "y": 142, "w": 92, "h": 80},
            {
                "id": "custom_bespoke",
                "brick": "raw_svg",
                "x": 750,
                "y": 152,
                "w": 64,
                "h": 60,
                "params": {
                    "svg": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 60">'
                    '<polygon points="32,4 60,56 4,56" fill="{{accent_light}}" stroke="{{accent}}" stroke-width="2"/>'
                    "</svg>"
                },
            },
            {"id": "cyc", "brick": "icon_cycle", "x": 848, "y": 164, "w": 36, "h": 36},
        ],
        "connectors": [
            {"id": "c1", "from": "inp.right", "to": "enc.left", "route": "straight"},
            {"id": "c2", "from": "enc.right", "to": "vbar.left", "route": "straight"},
            {"id": "c3", "from": "vbar.right", "to": "lora.left", "route": "straight"},
            {"id": "c4", "from": "lora.right", "to": "tens.left", "route": "straight"},
            {"id": "c5", "from": "tens.right", "to": "custom_bespoke.left", "route": "straight"},
            {"id": "c6", "from": "custom_bespoke.right", "to": "cyc.left", "route": "straight"},
        ],
        "annotations": [
            {"id": "eq1", "text": "L_{total} = L_{cls} + λ·L_{reg}", "x": 480, "y": 330, "size": 15.0, "italic": True, "math": True},
        ],
    }

    # 1. Assemble SVG directly with FigBricks
    svg_text, report = compile_assembly(spec, library_dir=FIGBRICKS_LIB, base_dir=tmp_path)
    assert validate_svg_string(svg_text) == []
    # Composites expanded (lora=2 trapezoids, tens=4 cuboids) + 5 atoms = 11 expanded bricks
    assert len(report["bricks"]) == 11

    # 2. Bridge to Native-First FigSmith scene.json v1 (with uniform target_width=1600 scaling!)
    scene_path = tmp_path / "scene.json"
    scene = assembly_to_scene_v1(
        spec,
        library_dir=FIGBRICKS_LIB,
        base_dir=tmp_path,
        out_scene_dir=tmp_path,
        native_primitives=True,
        target_width=1600.0,
    )
    assert scene["width"] == 1600.0
    assert scene["height"] == 700.0  # 420 * (1600 / 960)
    assert abs(scene["metadata"]["scaleFactor"] - (1600.0 / 960.0)) < 1e-3
    scene_path.write_text(json.dumps(scene, indent=2, ensure_ascii=False), encoding="utf-8")

    # Verify Native-First node breakdown
    node_types = [n["type"] for n in scene["nodes"]]
    assert node_types.count("rect") >= 4  # stage1 + lora frame + enc + vbar + image border
    assert node_types.count("text") >= 5  # Vision Encoder, ViT-B/16, Norm Layer, stage label, eq1
    assert node_types.count("image") == 1  # real sample_input.png
    assert node_types.count("svg") >= 7  # 2 lora trapezoids + 4 cuboids + raw_svg + icon_cycle + connectors

    # Verify rotated text & math runs emitted natively
    eq_node = next(n for n in scene["nodes"] if n["id"] == "eq1")
    assert eq_node["type"] == "text" and len(eq_node.get("runs", [])) == 3
    vbar_txt = next(n for n in scene["nodes"] if n["id"] == "text_vbar")
    assert vbar_txt["angle"] == -90.0

    # 3. Validate via FigSmith's strict validate_scene_file (0 errors AND 0 warnings!)
    vrep = validate_scene_file(scene_path)
    assert vrep.valid, f"FigSmith validate_scene errors: {vrep.errors}"
    assert vrep.warnings == [], f"Unexpected validate_scene warnings: {vrep.warnings}"

    # 4. Compile all the way to native PowerPoint (.pptx) and inspect OpenXML!
    pptx_path = tmp_path / "figure.pptx"
    summary = compile_scene_to_pptx(scene, pptx_path, base_dir=tmp_path)
    assert pptx_path.exists() and pptx_path.stat().st_size > 10_000
    assert summary["native_textboxes"] >= 7  # includes extracted trapezoid labels A_inv / B_inv
    assert summary["native_shapes"] >= 4
    assert summary["svg_blip_vectors"] >= 5
    assert summary["raster_images"] == 1

    with zipfile.ZipFile(pptx_path, "r") as zf:
        slide_xml = etree.fromstring(zf.read("ppt/slides/slide1.xml"))
        all_texts = "".join(t.text or "" for t in slide_xml.findall(f".//{{{A_NS}}}t"))
        assert "Vision Encoder" in all_texts
        assert "Norm Layer" in all_texts
        assert "Ainv" in all_texts and "Binv" in all_texts
        assert "Ltotal" in all_texts
        # Vector bricks embedded via OpenXML svgBlip
        assert len(slide_xml.findall(f".//{{{ASVG_NS}}}svgBlip")) >= 5


def test_suite_installer_installs_and_uninstalls_both_skills(tmp_path: Path) -> None:
    fake_home = tmp_path / "home"
    sibling = fake_home / ".gemini" / "config" / "skills" / "keep-me"
    sibling.mkdir(parents=True)
    (sibling / "SKILL.md").write_text("# keep\n", encoding="utf-8")

    res = install_suite(["all"], scope="global", mode="copy", home_dir=fake_home)
    assert len(res) == 6  # 2 skills * 3 hosts
    assert all(r["action"] == "copy" for r in res)

    for host_root in (
        fake_home / ".gemini" / "config" / "skills",
        fake_home / ".codex" / "skills",
        fake_home / ".claude" / "skills",
    ):
        assert (host_root / "figsmith" / "SKILL.md").exists()
        assert (host_root / "figbricks" / "SKILL.md").exists()
        assert (host_root / "figbricks" / "library" / "registry.json").exists()

    rem = uninstall_suite(["all"], scope="global", home_dir=fake_home)
    assert len(rem) == 6 and all(r["action"] == "removed" for r in rem)
    assert (sibling / "SKILL.md").exists()
