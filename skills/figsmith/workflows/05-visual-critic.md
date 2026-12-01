# Visual Critic Protocol (Mandatory Dual-Scale QA Loop)

A valid JSON or zero-exit export script does **NOT** guarantee visual quality.
Every exported figure MUST pass visual inspection before delivery.

## Step 1: Generate Dual-Scale Inspection Images

- **Whole-Figure Preview**:
  - Figma: full-frame `get_screenshot`
  - PPTX / SVG: `preview/whole.png` from `scripts/render_preview.py`
- **Enlarged Detail Crops** (2–4 dense regions: equations, small arrows,
  multi-line cards, tightly packed legends):
  ```bash
  uv run --with Pillow \
    python "<SKILL_ROOT>/scripts/crop_regions.py" \
    "local-outputs/<project-id>/preview/whole.png" \
    --scene "local-outputs/<project-id>/scene.json" \
    --out-dir "local-outputs/<project-id>/preview/crops"
  ```

## Step 2: Inspect Visually in Priority Order

View `whole.png` AND every generated crop using the host's native image reader,
auditing in strict priority order:

1. **Priority 1 — Scientific Content & Connections (Blockers)**:
   - Any missing, truncated, or misspelled label/formula compared to the Blueprint?
   - Any arrow pointing in the wrong direction, detached from its box edge, or
     crossing directly over text?
   - Are solid (inference) vs. dashed (training/supervision) semantics respected?
2. **Priority 2 — Readability & Editability (Blockers)**:
   - Any text overflowing its card border, awkwardly wrapping mid-symbol, or
     colliding with adjacent badges?
   - Is visual hierarchy clear across stage headers, module titles, and annotations?
   - Are all labels true editable text nodes (not baked raster images)?
3. **Priority 3 — Visual Balance & Publication Restraint (Polish)**:
   - Consistent padding, alignment along horizontal/vertical baselines, balanced
     whitespace, and restrained palette (<= 3 chromatic hues + neutrals).

## Step 3: Bounded Repair Loop (Max 3 Iterations)

- If Priority 1 or 2 defects exist, patch `scene.json` cleanly, re-run
  `validate_scene.py`, re-export, and re-inspect affected regions.
- Hard cap at **3 auto-fix iterations** to prevent runaway token spend.
- On delivery, honestly report:
  - Delivered file paths / Figma link
  - QA mode used (`figma_screenshot`, `libreoffice_native`, or `svg_proxy_only`)
  - Editable layer summary (native text count, native shape count, SVG vector count)
  - Any remaining minor approximations or physical print-size checks still pending.
