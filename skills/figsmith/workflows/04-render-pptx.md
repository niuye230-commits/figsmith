# Mode 4b: Render to Cross-Platform Native Editable PPTX

Use this workflow for PowerPoint output on **macOS, Linux, or Windows** with
zero COM/Office runtime dependency during generation.

## Editability Architecture

`scripts/scene_to_pptx.py` compiles `scene.json` using a **hybrid dual-track
OpenXML strategy**:
- **Native DrawingML Shapes**: Every container (`rect`), rounded module card,
  dashed zone box, text label (`text` with subscript/superscript `runs`), and
  simple connector becomes a native editable PowerPoint shape or text box with
  automatic font shrinking disabled (`<a:noAutofit/>`).
- **Lossless Embedded Vector Parts (`asvg:svgBlip`)**: Complex inline vector
  icons, tensor stacks, Bézier curves, and scientific primitives (`type: "svg"`)
  are embedded as true OpenXML SVG parts (`{96DAC541-7B7A-43D3-8B79-37D633B846F1}`,
  `http://schemas.microsoft.com/office/drawing/2016/SVG/main`) paired with an
  auto-rendered 300 DPI PNG fallback `<a:blip>` for universal compatibility
  across Office 2019/365, WPS, Keynote, and legacy viewers.
- **Genuine Raster Media**: Only `type: "image"` nodes (`input_rgb` /
  `output_result`) remain raster pictures.

## Step-by-Step Procedure

1. **Author & Validate Scene IR**:
   Write `local-outputs/<project-id>/scene.json` following `schemas/scene.v1.schema.json`.
   Configure `ppt.pointsPerUnit` (default `0.75`, mapping `1600 x 800` units to
   a crisp `16.67" x 8.33"` slide at 72 pt/in) so font sizes stay comfortable in
   PowerPoint (`>= 12 pt` editor size).
   Run static validation first:
   ```bash
   python3 "<SKILL_ROOT>/scripts/validate_scene.py" "local-outputs/<project-id>/scene.json"
   ```
2. **Compile Native PPTX** (use `$FIGSMITH_PYTHON`, active venv, or `uv run --with python-pptx --with resvg-py --with Pillow --with lxml python`):
   ```bash
   uv run --with python-pptx --with resvg-py --with Pillow --with lxml \
     python "<SKILL_ROOT>/scripts/scene_to_pptx.py" \
     "local-outputs/<project-id>/scene.json" \
     "local-outputs/<project-id>/<project-id>.pptx"
   ```
3. **Render Visual Preview for Critic Loop**:
   ```bash
   uv run --with resvg-py --with pypdfium2 --with Pillow \
     python "<SKILL_ROOT>/scripts/render_preview.py" \
     --scene "local-outputs/<project-id>/scene.json" \
     --pptx "local-outputs/<project-id>/<project-id>.pptx" \
     --out-dir "local-outputs/<project-id>/preview"
   ```
   - If LibreOffice (`soffice`) is installed, it renders the actual `.pptx` to
     PDF and PNG (`qa_mode: "libreoffice_native"`).
   - If LibreOffice is absent, it gracefully falls back to rendering the
     same-source SVG via `resvg-py` (`qa_mode: "svg_proxy_only"`) and records
     that transparently in the QA report.
4. **Execute Mandatory Visual Critic**:
   Follow [05-visual-critic.md](05-visual-critic.md) before delivering.
