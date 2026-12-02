# Mode 4a: Render to Native Editable Figma (Loose-Coupling Handoff)

`figsmith` uses **Option A (Loose-Coupling Interoperability)**: its `scene.json`
conforms 100% to `paper-figure-to-figma` Scene IR v1 so it hands off cleanly to
connected Figma MCP tools without duplicating Figma Plugin API compilers.

## Prerequisites Discovery (Do Not Assume)

1. Check whether Figma MCP write tools (e.g., `use_figma`, `create_new_file`,
   `get_screenshot`) are available in the active host.
2. Check whether companion skills `paper-figure-to-figma` and `figma-use` are
   installed and load them **before** calling `use_figma`.

## Step 0: Produce Validated `scene.json` from the Selected Track

- **Track 1 (`figbricks` SSOT = `assembly.json`)**:
  1. Author `local-outputs/<project-id>/assembly.json` (after harvesting any
     approved reusable gaps into `~/.cache/figsmith/user_bricks/`).
  2. Bridge directly to FigSmith Scene IR with matching physical canvas width
     (`1600` CVPR double-column / `1400` NeurIPS / `840` single-column):
     ```bash
     python3 "<FIGBRICKS_ROOT>/scripts/assembly_to_scene.py" \
       "local-outputs/<project-id>/assembly.json" \
       --target-width 1600 \
       --out-scene "local-outputs/<project-id>/scene.json"
     ```
     *(Skip `figbricks`'s standalone PNG Critic loop — Visual Critic runs once on
     the actual Figma screenshot in Step 5.)*
- **Track 2 (Direct IR SSOT = `scene.json`)**:
  Author `local-outputs/<project-id>/scene.json` directly following
  `schemas/scene.v1.schema.json`.
- **Track 3 (Concept / Hybrid Asset)**:
  Embed any approved text-free illustration via `data_slot` / `type: "image"`,
  or reconstruct the selected layout cleanly via Track 1 or Track 2 above.

## Execution Path A — Figma MCP + Companion Skills Available

1. Validate `local-outputs/<project-id>/scene.json`:
   ```bash
   python3 "<SKILL_ROOT>/scripts/validate_scene.py" "local-outputs/<project-id>/scene.json"
   ```
   Ensure zero schema errors, zero disallowed SVG tags (`<text>`, `<image>`,
   `<script>`, `<foreignObject>`, external URLs), only `paper-figure-to-figma`
   supported `visualFeatures[].kind` values (`linear_gradient`,
   `translucent_backplate`, `curve`), ASCII section markers (`[1]`, `(a)`), and
   no critical text overflows.
2. If the scene uses real RGB paper inputs/outputs or Track 3 text-free
   illustrations (`type: "image"`), upload them via the Figma asset upload tool
   and record the returned `imageHash` map.
3. Follow `paper-figure-to-figma`'s bundling & staged `use_figma` execution
   (`bundle_figma.py`, using `--panel` or `--node-range` batching when needed).
4. Persist target `fileKey` and root `nodeId` in
   `local-outputs/<project-id>/figma-target.json` (never save OAuth tokens).
5. Proceed immediately to [05-visual-critic.md](05-visual-critic.md) using Figma
   `get_screenshot` for whole-figure + enlarged detail QA.

## Execution Path B — Figma MCP Not Connected (Graceful Fallback)

Never dead-end the user when Figma MCP is absent or unauthenticated:
1. Still produce, validate, and visually verify `local-outputs/<project-id>/scene.json`
   using `scripts/scene_to_svg.py` + `scripts/render_preview.py`.
2. Offer one-click native `.pptx` export via `scripts/scene_to_pptx.py` so the
   user immediately gets a natively editable artifact.
3. Clearly report the exact missing Figma prerequisite (e.g., connect Figma MCP
   or install `paper-figure-to-figma`) and note that `scene.json` is ready for
   instant Figma import later with zero rework.
