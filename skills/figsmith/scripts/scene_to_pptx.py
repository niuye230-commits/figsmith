#!/usr/bin/env python3
"""Cross-platform native editable PPTX compiler for FigSmith Scene IR v1.

Works identically on macOS, Linux, and Windows with zero PowerPoint/COM runtime:
- `rect` nodes -> native DrawingML shapes (solid, linear gradient, rounded corners, custom dash, opacity)
- `text` nodes -> native PowerPoint textboxes (noAutofit, exact margins, subscript/superscript runs, rotation)
- `svg` nodes  -> native straight connectors for simple solid `pptNative` arrows; lossless OpenXML
                  `asvg:svgBlip` ({96DAC541-7B7A-43D3-8B79-37D633B846F1}) vector parts with
                  high-res PNG fallback for all complex scientific vector primitives
- `image` nodes -> genuine raster RGB figures (input_rgb / output_result) with aspect-fit support
"""

from __future__ import annotations

import argparse
import io
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from lxml import etree
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.oxml.ns import qn
from pptx.util import Pt

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from scene_to_svg import _build_line_segments  # noqa: E402

SVG_EXT_URI = "{96DAC541-7B7A-43D3-8B79-37D633B846F1}"
ASVG_NS = "http://schemas.microsoft.com/office/drawing/2016/SVG/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

HEX_RE = re.compile(r"^#([0-9A-Fa-f]{6})$")


def _parse_rgb(hex_color: str) -> RGBColor:
    m = HEX_RE.match(hex_color.strip())
    if not m:
        raise ValueError(f"Expected 6-digit hex color, got: {hex_color!r}")
    return RGBColor.from_string(m.group(1).upper())


def _apply_srgb_alpha(elem: etree._Element, opacity: float) -> None:
    if opacity >= 0.999:
        return
    alpha_val = str(max(0, min(100000, int(round(opacity * 100000)))))
    for srgb in elem.findall(f".//{{{A_NS}}}srgbClr"):
        for old in srgb.findall(f"{{{A_NS}}}alpha"):
            srgb.remove(old)
        alpha = etree.SubElement(srgb, f"{{{A_NS}}}alpha")
        alpha.set("val", alpha_val)


def _apply_linear_gradient(sp_pr: etree._Element, grad: dict[str, Any], opacity: float = 1.0) -> None:
    for tag in ("noFill", "solidFill", "gradFill", "blipFill", "pattFill"):
        for old in sp_pr.findall(f"{{{A_NS}}}{tag}"):
            sp_pr.remove(old)

    grad_fill = etree.SubElement(sp_pr, f"{{{A_NS}}}gradFill")
    grad_fill.set("rotWithShape", "1")
    gs_lst = etree.SubElement(grad_fill, f"{{{A_NS}}}gsLst")
    for stop in grad.get("stops", []):
        gs = etree.SubElement(gs_lst, f"{{{A_NS}}}gs")
        pos = max(0, min(100000, int(round(float(stop["offset"]) * 100000))))
        gs.set("pos", str(pos))
        srgb = etree.SubElement(gs, f"{{{A_NS}}}srgbClr")
        srgb.set("val", str(stop["color"]).lstrip("#").upper())
        eff_op = float(stop.get("opacity", 1.0)) * opacity
        if eff_op < 0.999:
            alpha = etree.SubElement(srgb, f"{{{A_NS}}}alpha")
            alpha.set("val", str(max(0, min(100000, int(round(eff_op * 100000))))))

    lin = etree.SubElement(grad_fill, f"{{{A_NS}}}lin")
    angle = "5400000" if grad.get("direction", "vertical") == "vertical" else "0"
    lin.set("ang", angle)
    lin.set("scaled", "1")


def _apply_custom_dash(ln_elem: etree._Element, dash_str: str, stroke_w: float) -> None:
    nums = [float(tok) for tok in dash_str.split() if tok.strip()]
    if not nums:
        return
    if len(nums) == 1:
        nums = [nums[0], nums[0]]
    sw = max(stroke_w, 0.5)
    for tag in ("prstDash", "custDash"):
        for old in ln_elem.findall(f"{{{A_NS}}}{tag}"):
            ln_elem.remove(old)
    cust = etree.SubElement(ln_elem, f"{{{A_NS}}}custDash")
    for i in range(0, len(nums) - 1, 2):
        ds = etree.SubElement(cust, f"{{{A_NS}}}ds")
        ds.set("d", str(max(10000, int(round((nums[i] / sw) * 100000)))))
        ds.set("sp", str(max(10000, int(round((nums[i + 1] / sw) * 100000)))))


def _rasterize_svg_fallback(svg_str: str, w_px: int, h_px: int, zoom: float = 3.0) -> bytes:
    """Render high-res PNG fallback bytes for an inline SVG node."""
    try:
        import resvg_py  # type: ignore

        return resvg_py.svg_to_bytes(svg_string=svg_str, zoom=float(zoom))
    except ImportError:
        pass

    # Pure Pillow fallback placeholder (ensures package stays valid even without resvg_py)
    pw = max(64, int(round(w_px * 2)))
    ph = max(64, int(round(h_px * 2)))
    im = Image.new("RGBA", (pw, ph), (255, 255, 255, 0))
    draw = ImageDraw.Draw(im)
    draw.rectangle([1, 1, pw - 2, ph - 2], outline=(148, 163, 184, 180), width=2)
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def _try_extract_simple_straight_arrow(svg_str: str) -> dict[str, Any] | None:
    """Detect simple solid straight single-segment arrow eligible for native DrawingML connector."""
    try:
        root = ET.fromstring(svg_str)
    except ET.ParseError:
        return None

    # Any gradient/defs/curves -> keep lossless svgBlip instead of approximating
    tags = [el.tag.rsplit("}", 1)[-1] for el in root.iter()]
    if any(t in ("defs", "linearGradient", "radialGradient", "circle", "rect", "ellipse") for t in tags):
        return None

    vb = root.attrib.get("viewBox", "")
    vb_parts = [float(v) for v in re.split(r"[\s,]+", vb.strip()) if v]
    if len(vb_parts) != 4 or vb_parts[2] <= 0 or vb_parts[3] <= 0:
        return None
    vx, vy, vw, vh = vb_parts

    lines: list[tuple[float, float, float, float, str, float, str | None]] = []
    has_arrowhead = False

    for el in root.iter():
        t = el.tag.rsplit("}", 1)[-1]
        if t == "polygon":
            has_arrowhead = True
        elif t == "line":
            stroke = el.attrib.get("stroke", "")
            if not HEX_RE.match(stroke):
                return None
            sw = float(el.attrib.get("stroke-width", "2"))
            dash = el.attrib.get("stroke-dasharray")
            lines.append(
                (
                    float(el.attrib["x1"]),
                    float(el.attrib["y1"]),
                    float(el.attrib["x2"]),
                    float(el.attrib["y2"]),
                    stroke,
                    sw,
                    dash,
                )
            )
        elif t == "path":
            d = el.attrib.get("d", "").strip()
            stroke = el.attrib.get("stroke", "")
            if not HEX_RE.match(stroke):
                return None
            m = re.fullmatch(
                r"M\s*(-?\d+(?:\.\d+)?)[,\s]+(-?\d+(?:\.\d+)?)\s+L\s*(-?\d+(?:\.\d+)?)[,\s]+(-?\d+(?:\.\d+)?)",
                d,
            )
            if not m:
                return None
            sw = float(el.attrib.get("stroke-width", "2"))
            dash = el.attrib.get("stroke-dasharray")
            lines.append(
                (
                    float(m.group(1)),
                    float(m.group(2)),
                    float(m.group(3)),
                    float(m.group(4)),
                    stroke,
                    sw,
                    dash,
                )
            )

    if len(lines) != 1:
        return None

    x1, y1, x2, y2, stroke, sw, dash = lines[0]
    return {
        "vx": vx,
        "vy": vy,
        "vw": vw,
        "vh": vh,
        "x1": x1,
        "y1": y1,
        "x2": x2,
        "y2": y2,
        "stroke": stroke,
        "sw": sw,
        "dash": dash,
        "arrowhead": has_arrowhead,
    }


def _add_native_connector(slide: Any, node: dict[str, Any], arrow_info: dict[str, Any], ppu: float) -> Any:
    x = float(node["x"])
    y = float(node["y"])
    w = float(node["w"])
    h = float(node["h"])

    sx = w / arrow_info["vw"]
    sy = h / arrow_info["vh"]
    bx = x + (arrow_info["x1"] - arrow_info["vx"]) * sx
    by = y + (arrow_info["y1"] - arrow_info["vy"]) * sy
    ex = x + (arrow_info["x2"] - arrow_info["vx"]) * sx
    ey = y + (arrow_info["y2"] - arrow_info["vy"]) * sy

    conn = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT,
        Pt(bx * ppu),
        Pt(by * ppu),
        Pt(ex * ppu),
        Pt(ey * ppu),
    )
    conn.name = f"{node['id']} | {node['name']}"
    conn.line.color.rgb = _parse_rgb(arrow_info["stroke"])
    conn.line.width = Pt(arrow_info["sw"] * ppu)
    conn.shadow.inherit = False

    ln = conn._element.spPr.find(f"{{{A_NS}}}ln")
    if ln is not None:
        if arrow_info["dash"]:
            _apply_custom_dash(ln, arrow_info["dash"], arrow_info["sw"])
        if arrow_info["arrowhead"]:
            tail = etree.SubElement(ln, f"{{{A_NS}}}tailEnd")
            tail.set("type", "triangle")
            tail.set("w", "med")
            tail.set("len", "med")
    return conn


def _add_svg_blip_shape(
    slide: Any,
    node: dict[str, Any],
    svg_index: int,
    ppu: float,
) -> Any:
    x = float(node["x"])
    y = float(node["y"])
    w = float(node["w"])
    h = float(node["h"])
    svg_str = str(node["svg"])

    png_bytes = _rasterize_svg_fallback(svg_str, int(round(w)), int(round(h)), zoom=3.0)
    pic = slide.shapes.add_picture(
        io.BytesIO(png_bytes),
        Pt(x * ppu),
        Pt(y * ppu),
        Pt(w * ppu),
        Pt(h * ppu),
    )
    pic.name = f"{node['id']} | {node['name']}"

    # Register true SVG vector part inside the OPC package
    svg_bytes = svg_str.encode("utf-8")
    partname = PackURI(f"/ppt/media/figsmith_vec_{svg_index:04d}.svg")
    svg_part = Part(
        partname=partname,
        content_type="image/svg+xml",
        package=slide.part.package,
        blob=svg_bytes,
    )
    svg_rid = slide.part.relate_to(svg_part, RT.IMAGE)

    # Inject Microsoft Office [MS-ODRAWXML] asvg:svgBlip extension into <a:blip>
    blip = pic._element.find(f".//{{{A_NS}}}blip")
    if blip is None:
        raise RuntimeError(f"Could not locate <a:blip> on picture shape for node {node['id']}")

    ext_lst = blip.find(f"{{{A_NS}}}extLst")
    if ext_lst is None:
        ext_lst = etree.SubElement(blip, f"{{{A_NS}}}extLst")

    ext = etree.SubElement(ext_lst, f"{{{A_NS}}}ext")
    ext.set("uri", SVG_EXT_URI)
    svg_blip = etree.Element(f"{{{ASVG_NS}}}svgBlip", nsmap={"asvg": ASVG_NS})
    svg_blip.set(qn("r:embed"), svg_rid)
    ext.append(svg_blip)
    return pic


def _add_rect_shape(slide: Any, node: dict[str, Any], ppu: float) -> Any:
    x = float(node["x"])
    y = float(node["y"])
    w = float(node["w"])
    h = float(node["h"])
    r = float(node.get("r", 0.0))
    opacity = float(node.get("opacity", 1.0))

    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if r > 0 else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Pt(x * ppu), Pt(y * ppu), Pt(w * ppu), Pt(h * ppu))
    shape.name = f"{node['id']} | {node['name']}"
    shape.shadow.inherit = False

    if r > 0:
        min_dim = max(min(w, h), 1.0)
        shape.adjustments[0] = max(0.0, min(0.5, r / min_dim))

    fill = node.get("fill", "none")
    if isinstance(fill, dict) and fill.get("type") == "linear":
        _apply_linear_gradient(shape._element.spPr, fill, opacity=opacity)
    elif isinstance(fill, str) and fill != "none":
        shape.fill.solid()
        shape.fill.fore_color.rgb = _parse_rgb(fill)
        if opacity < 0.999:
            solid_fill = shape._element.spPr.find(f"{{{A_NS}}}solidFill")
            if solid_fill is not None:
                _apply_srgb_alpha(solid_fill, opacity)
    else:
        shape.fill.background()

    stroke = node.get("stroke", "none")
    sw = float(node.get("sw", 1.0))
    if isinstance(stroke, str) and stroke != "none" and sw > 0:
        shape.line.color.rgb = _parse_rgb(stroke)
        shape.line.width = Pt(sw * ppu)
        ln = shape._element.spPr.find(f"{{{A_NS}}}ln")
        if ln is not None:
            if opacity < 0.999:
                _apply_srgb_alpha(ln, opacity)
            dash = node.get("dash")
            if dash:
                _apply_custom_dash(ln, str(dash), sw)
    else:
        shape.line.fill.background()

    return shape


def _add_text_shape(slide: Any, node: dict[str, Any], default_family: str, ppu: float) -> Any:
    x = float(node["x"])
    y = float(node["y"])
    w = float(node["w"])
    h = float(node["h"])
    txt = str(node.get("text", ""))
    size = float(node.get("size", 16))
    family = str(node.get("family", default_family))
    weight = str(node.get("weight", "Regular"))
    color = str(node.get("color", "#1E293B"))
    align = str(node.get("align", "left"))
    valign = str(node.get("valign", "middle"))
    line_height = node.get("lineHeight")
    runs = node.get("runs") or []
    angle = node.get("angle")

    tb = slide.shapes.add_textbox(Pt(x * ppu), Pt(y * ppu), Pt(w * ppu), Pt(h * ppu))
    tb.name = f"{node['id']} | {node['name']}"
    if angle:
        tb.rotation = float(angle)

    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(2)
    tf.margin_right = Pt(2)
    tf.margin_top = Pt(1)
    tf.margin_bottom = Pt(1)

    anchor_map = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}
    tf.vertical_anchor = anchor_map.get(valign, MSO_ANCHOR.MIDDLE)
    tf.auto_size = MSO_AUTO_SIZE.NONE

    # Explicitly guarantee <a:noAutofit/> inside <a:bodyPr> so PowerPoint never shrinks text
    body_pr = tf._txBody.find(f"{{{A_NS}}}bodyPr")
    if body_pr is not None:
        for tag in ("normAutofit", "spAutoFit", "noAutofit"):
            for old in body_pr.findall(f"{{{A_NS}}}{tag}"):
                body_pr.remove(old)
        etree.SubElement(body_pr, f"{{{A_NS}}}noAutofit")

    align_map = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}
    pp_align = align_map.get(align, PP_ALIGN.LEFT)

    lines = txt.split("\n")
    char_cursor = 0
    for line_i, line_str in enumerate(lines):
        p = tf.paragraphs[0] if line_i == 0 else tf.add_paragraph()
        p.alignment = pp_align
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        if line_height:
            p.line_spacing = Pt(float(line_height) * ppu)

        segs = _build_line_segments(line_str, char_cursor, runs, size, weight, color, family)
        char_cursor += len(line_str) + 1

        if not segs:
            run = p.add_run()
            run.text = ""
            continue

        for seg in segs:
            run = p.add_run()
            run.text = seg["text"]
            run.font.name = seg["family"]
            run.font.size = Pt(float(seg["size"]) * ppu)
            seg_w = str(seg["weight"]).lower()
            run.font.bold = "bold" in seg_w
            run.font.italic = "italic" in seg_w
            run.font.color.rgb = _parse_rgb(seg["color"])

            baseline = float(seg["baseline"])
            if abs(baseline) > 1e-4:
                r_pr = run._r.get_or_add_rPr()
                r_pr.set("baseline", str(int(round(baseline * 100000))))

    return tb


def _add_image_shape(
    slide: Any,
    node: dict[str, Any],
    assets: dict[str, Any],
    base_dir: Path,
    ppu: float,
) -> Any:
    x = float(node["x"])
    y = float(node["y"])
    w = float(node["w"])
    h = float(node["h"])
    asset_key = str(node.get("asset", ""))
    asset_def = assets.get(asset_key, {})
    rel_path = asset_def.get("path")

    img_path = Path(rel_path) if rel_path else None
    if img_path and not img_path.is_absolute():
        cand = base_dir / img_path
        if cand.exists():
            img_path = cand

    if not img_path or not img_path.exists():
        # Clean dashed placeholder box when RGB asset file is not yet staged locally
        ph = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(x * ppu), Pt(y * ppu), Pt(w * ppu), Pt(h * ppu))
        ph.name = f"{node['id']} | [Missing Image: {asset_key}]"
        ph.fill.solid()
        ph.fill.fore_color.rgb = RGBColor(0xF1, 0xF5, 0xF9)
        ph.line.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
        ph.line.width = Pt(1.2)
        ph.text = f"[Image: {asset_key}]"
        return ph

    with Image.open(img_path) as im:
        crop = asset_def.get("crop")
        if crop:
            im = im.crop(tuple(int(round(v)) for v in crop))
        iw, ih = im.size
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        buf.seek(0)

    fit = str(node.get("fit", "contain"))
    if fit == "contain" and iw > 0 and ih > 0:
        scale = min(w / iw, h / ih)
        draw_w = iw * scale
        draw_h = ih * scale
        draw_x = x + (w - draw_w) / 2.0
        draw_y = y + (h - draw_h) / 2.0
    else:
        draw_x, draw_y, draw_w, draw_h = x, y, w, h

    pic = slide.shapes.add_picture(
        buf,
        Pt(draw_x * ppu),
        Pt(draw_y * ppu),
        Pt(draw_w * ppu),
        Pt(draw_h * ppu),
    )
    pic.name = f"{node['id']} | {node['name']}"
    return pic


def compile_scene_to_pptx(
    scene: dict[str, Any],
    output_path: Path,
    base_dir: Path | None = None,
) -> dict[str, Any]:
    base_dir = base_dir or Path.cwd()
    ppt_cfg = scene.get("ppt") or {}
    ppu = float(ppt_cfg.get("pointsPerUnit", 0.75))
    policy = scene.get("typographyPolicy") or {}
    default_family = str(policy.get("defaultFamily", "Arial"))
    assets = scene.get("assets") or {}

    prs = Presentation()
    prs.slide_width = Pt(float(scene["width"]) * ppu)
    prs.slide_height = Pt(float(scene["height"]) * ppu)
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    bg = scene.get("background", "#ffffff")
    if isinstance(bg, str) and HEX_RE.match(bg):
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = _parse_rgb(bg)

    summary = {
        "output_pptx": str(output_path),
        "points_per_unit": ppu,
        "slide_size_pt": [round(float(scene["width"]) * ppu, 2), round(float(scene["height"]) * ppu, 2)],
        "native_shapes": 0,
        "native_textboxes": 0,
        "native_connectors": 0,
        "svg_blip_vectors": 0,
        "raster_images": 0,
    }

    svg_counter = 0
    for node in scene.get("nodes", []):
        ntype = node["type"]
        if ntype == "rect":
            _add_rect_shape(slide, node, ppu)
            summary["native_shapes"] += 1
        elif ntype == "text":
            _add_text_shape(slide, node, default_family, ppu)
            summary["native_textboxes"] += 1
        elif ntype == "svg":
            arrow_info = _try_extract_simple_straight_arrow(str(node["svg"])) if node.get("pptNative") else None
            if arrow_info is not None:
                _add_native_connector(slide, node, arrow_info, ppu)
                summary["native_connectors"] += 1
            else:
                svg_counter += 1
                _add_svg_blip_shape(slide, node, svg_counter, ppu)
                summary["svg_blip_vectors"] += 1
        elif ntype == "image":
            _add_image_shape(slide, node, assets, base_dir, ppu)
            summary["raster_images"] += 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compile FigSmith scene.json to cross-platform native PPTX.")
    parser.add_argument("scene", type=Path, help="Input scene.json path")
    parser.add_argument("output", type=Path, help="Output .pptx path")
    args = parser.parse_args(argv)

    scene = json.loads(args.scene.read_text(encoding="utf-8"))
    summary = compile_scene_to_pptx(scene, args.output, base_dir=args.scene.resolve().parent)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
