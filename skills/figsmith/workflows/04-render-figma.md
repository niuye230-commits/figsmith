# Mode 4a: Render to Native Editable Figma (Loose-Coupling Handoff)

`figsmith` uses **Option A (Loose-Coupling Interoperability)**: its `scene.json`
conforms 100% to `paper-figure-to-figma` Scene IR v1 so it hands off cleanly to
connected Figma MCP tools without duplicating Figma Plugin API compilers.

## Prerequisites Discovery (Do Not Assume)

1. Check whether Figma MCP write tools (e.g., `use_figma`, `create_new_file`,
   `get_screenshot`) are available in the active host.
2. Check whether companion skills `paper-figure-to-figma` and `figma-use` are
   installed and load them **before** calling `use_figma`.

## Execution Path A — Figma MCP + Companion Skills Available

1. Author and validate `local-outputs/<project-id>/scene.json` using:
   ```bash
   python3 "<SKILL_ROOT>/scripts/validate_scene.py" "local-outputs/<project-id>/scene.json"
   ```
   Ensure zero schema errors, zero disallowed SVG tags (`<text>`, `<image>`,
   `<script>`, `<foreignObject>`, external URLs), only `paper-figure-to-figma`
   supported `visualFeatures[].kind` values (`linear_gradient`,
   `translucent_backplate`, `curve`), ASCII section markers (`[1]`, `(a)`) rather
   than circled Unicode numerals that trigger bold font fallback, and no critical
   text overflows.
2. If the scene uses real RGB paper inputs/outputs (`type: "image"`), ensure
   only genuine dataset photos/results remain raster images; upload them via the
   Figma asset upload tool and record the returned `imageHash` map.
3. Follow `paper-figure-to-figma`'s bundling & staged `use_figma` execution
   (`bundle_figma.py`, using `--panel` or `--node-range` batching when needed).
4. Persist target `fileKey` and root `nodeId` in
   `local-outputs/<project-id>/figma-target.json` (never save OAuth tokens).
5. Proceed immediately to [05-visual-critic.md](05-visual-critic.md) using Figma
   `get_screenshot` for whole-figure + enlarged detail QA.

## Execution Path B — Figma MCP Not Connected (Graceful Fallback)

Never dead-end the user when Figma MCP is absent or unauthenticated:
1. Still author, validate, and visually verify `local-outputs/<project-id>/scene.json`
   using `scripts/scene_to_svg.py` + `scripts/render_preview.py`.
2. Also offer or export a native `.pptx` via `scripts/scene_to_pptx.py` so the
   user immediately gets a natively editable artifact.
3. Clearly report the exact missing Figma prerequisite (e.g., connect Figma MCP
   or install `paper-figure-to-figma`) and note that `scene.json` is ready for
   instant Figma import later with zero rework.
