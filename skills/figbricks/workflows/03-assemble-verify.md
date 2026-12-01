# Mode 3: Declarative Assembly & Visual Verification (拼装整图 / 还原配图)

Use this workflow when assembling a new scientific figure from library bricks OR reconstructing a source scientific figure from its decomposed bricks.

---

## Step 1: Plan Layout & Select Bricks

1. Query `scripts/search_bricks.py` to confirm every needed `brick_id` exists in `registry.json`. (If a key visual primitive is missing, harvest it first via [workflows/01-decompose-harvest.md](01-decompose-harvest.md).)
2. Define a clean coordinate grid for `canvas` (typical double-column paper overview: `1100–1300 × 420–620`; single-column module zoom: `560–720 × 360–520`).
3. Choose one coherent base `theme` preset plus optional named `palettes` for semantic branches (e.g., `"visual_branch"`, `"text_branch"`, `"fusion"`, `"supervision"`). Never mix clashing rainbow colors.
4. Keep consistent horizontal/vertical alignment:
   - Align brick centers along clean horizontal tracks (`cy = 180`, `cy = 340`, etc.) so horizontal arrows stay straight and crisp.
   - Leave at least `40–65 px` horizontal gutter between bricks for arrows and edge labels.
   - Place stage `groups` with generous inner padding (`18–26 px` on sides, `34–40 px` at top to clear the group title).

---

## Step 2: Author `assembly.json`

Write `local-outputs/<project-id>/assembly.json` matching `schemas/assembly.schema.json`:
- `groups`: background dashed/solid stage containers.
- `bricks`: instances referencing `brick` IDs, `(x, y, w, h)`, optional `palette` / `themeOverrides`, `params`, and optional external `caption`.
- `connectors`: semantic port-to-port wiring (`"from": "enc.right"`, `"to": "fuse.left"`), `route` (`straight`, `orthogonal`, `hv`, `vh`, `curved`), optional `via` waypoints to prevent crossings, `style` (`solid` for forward inference, `dashed` for supervision/gradients/skip paths), and concise `label`.
- `annotations`: optional section headers or compact equations.

---

## Step 3: Compile & Dual-Check Visual QA

1. Compile editable SVG + high-DPI PNG:
   ```bash
   uv run --with resvg-py --with Pillow python "<SKILL_ROOT>/scripts/assemble_figure.py" \
     local-outputs/<project-id>/assembly.json \
     --out-svg local-outputs/<project-id>/figure.svg \
     --out-png local-outputs/<project-id>/figure.png
   ```
2. Inspect `figure.png` with `read_file` (and compare side-by-side against the original source figure if doing a round-trip reconstruction).
3. Audit strictly in order:
   - **No overlaps / collisions**: No text crossing arrows, no arrows passing through brick interiors, no group titles colliding with top bricks.
   - **Port alignment & routing**: Arrows enter/exit cleanly at ports; parallel branches look symmetric; no awkward jagged jogs.
   - **Scientific faithfulness**: Every label, dimension, and supervision arrow matches the user's method or source figure.
   - **Visual hierarchy**: Primary contribution / fusion modules stand out clearly via accent color; whitespace feels balanced.
4. If defects exist, adjust coordinates / `via` waypoints / brick sizes in `assembly.json` and re-compile (up to 3 visual polish iterations).

---

## Step 4: Optional FigSmith Bridge (PPTX / Figma Handoff)

If the user also wants native PowerPoint (`.pptx`) or Figma canvas layers:
```bash
python3 "<SKILL_ROOT>/scripts/assembly_to_scene.py" \
  local-outputs/<project-id>/assembly.json \
  --out-scene local-outputs/<project-id>/scene.json
```
Then hand `scene.json` directly to `figsmith` (`workflows/04-render-pptx.md` or `workflows/04-render-figma.md`).
