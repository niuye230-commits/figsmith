# Mode 4c: Render to Publication-Grade SVG & High-DPI PNG

Use this workflow for crisp vector previews (especially as Claude Code's
direct-vector proposal path) or camera-ready LaTeX/Overleaf vector figures.

## Step-by-Step Procedure

1. **Produce & Validate `scene.json` from the Selected Track**:
   - **Track 1 (`figbricks` SSOT = `assembly.json`)**:
     Author `local-outputs/<project-id>/assembly.json` and bridge with
     `--target-width <1600|1400|840>`:
     ```bash
     python3 "<FIGBRICKS_ROOT>/scripts/assembly_to_scene.py" \
       "local-outputs/<project-id>/assembly.json" \
       --target-width 1600 \
       --out-scene "local-outputs/<project-id>/scene.json"
     ```
     *(Skip standalone `figbricks` PNG QA — Visual Critic runs once in Step 4.)*
   - **Track 2 (Direct IR SSOT = `scene.json`)**:
     Author `local-outputs/<project-id>/scene.json` directly.
   - Validate with 0 errors:
     ```bash
     python3 "<SKILL_ROOT>/scripts/validate_scene.py" "local-outputs/<project-id>/scene.json"
     ```
2. **Compile Standalone SVG**:
   ```bash
   python3 "<SKILL_ROOT>/scripts/scene_to_svg.py" \
     "local-outputs/<project-id>/scene.json" \
     "local-outputs/<project-id>/<project-id>.svg"
   ```
   - Preserves clean layer grouping (`<g id="panel_...">`), linear gradients,
     dashed strokes, rich `<tspan>` subscript/superscript runs, and inlined
     vector primitives.
   - Avoids external font URLs or `<foreignObject>` so Inkscape, Illustrator,
     Affinity, and `rsvg-convert`/`resvg` render identically.
3. **Export High-DPI PNG Preview (and Optional Print-DPI PNG)**:
   ```bash
   uv run --with resvg-py --with Pillow \
     python "<SKILL_ROOT>/scripts/render_preview.py" \
     --scene "local-outputs/<project-id>/scene.json" \
     --svg "local-outputs/<project-id>/<project-id>.svg" \
     --out-dir "local-outputs/<project-id>/preview" \
     --scale 2.0
   ```
   - Use `--scale 2.0` (or compute exact pixel width for 300/600 DPI from
     `metadata.physicalWidthMm`) when exporting print-ready PNGs.
4. **Execute Unified Visual Critic (Single Loop, ≤ 3 Fixes)**:
   Follow [05-visual-critic.md](05-visual-critic.md) before delivering.
