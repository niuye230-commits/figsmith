# Mode 1: Decompose & Harvest (拆图抽离通用模块入库)

Use this workflow when the user provides a scientific figure (image or PDF page) and asks to analyze it, extract reusable SVG modules, and optionally reassemble the figure from those modules.

---

## Step 1: Visual Inventory & Deduplication

1. Inspect the source figure carefully with `read_file`.
2. Run `python3 "<SKILL_ROOT>/scripts/search_bricks.py"` to see all existing bricks in the library.
3. Produce a concise **Decomposition Inventory Table** for every distinct visual component in the source figure:
   - **Visual Element in Source Figure** (e.g., "3D blue feature map", "Frozen CLIP encoder", "Cross-Attention block", "LiDAR sensor icon", "RGB input photo")
   - **Classification (Atomic Decomposition Rule — 必须先拆小，再存组合参考)**:
     - `REUSE_ATOM` / `REUSE_COMPOSITE` — Already covered by an existing atom or composite recipe (specify `brick_id` + params/theme override).
     - `HARVEST_STATIC_ATOM` — New **indivisible** fixed-aspect icon, scientific device, or operator glyph (`library/static/<id>.svg`).
     - `HARVEST_PARAMETRIC_ATOM` — New **indivisible** geometric primitive that cannot be built by combining existing atoms (`library/parametric/custom/<id>.py` + `.meta.json`).
     - `HARVEST_COMPOSITE` — Recurring multi-element pattern built from 2+ existing Tier-1 Atoms (e.g. opposing trapezoids `A -> B`, stacked rounded rects, `Conv | BN` pair, Cost → Transport pair). Save as declarative `library/composites/<id>.composite.json` so future tasks have a ready-made assembly reference without losing atomic granularity!
     - `DATA_SLOT` — Real photograph, microscope image, segmentation mask, or experimental plot (do NOT vectorize into a generic sticker; use `data_slot` with `imagePath`).
   - **Generic Brick ID** (`snake_case`, domain-reusable name, NEVER paper-specific like `paper2025_block_a`).

> Present the inventory clearly if there are many new bricks to harvest, or proceed directly when the user asked for end-to-end extraction + reassembly.

---

## Step 2: Author Generic Reusable Bricks (Write to `~/.cache/figsmith/user_bricks/`)

> **Storage Rule**: Always write newly harvested user bricks into the writable user overlay directory `<USER_BRICKS>` = `~/.cache/figsmith/user_bricks/` (or `--user-library` / `$FIGBRICKS_USER_LIBRARY`), NEVER mutating the read-only built-in `SKILL_ROOT/library/`. User bricks automatically merge with and override built-in bricks and survive `figsmith` upgrades.

### A. Authoring a Static Brick (`HARVEST_STATIC_ATOM`)
1. Write `<USER_BRICKS>/static/<brick_id>.svg`:
   - Clean explicit `viewBox="0 0 W H"` tightly framing the artwork with ~2–4px margin.
   - **NO hardcoded single-paper palette hexes**: replace colors with semantic theme tokens:
     `{{primary}}`, `{{primary_light}}`, `{{primary_mid}}`, `{{accent}}`, `{{accent_light}}`, `{{secondary}}`, `{{surface}}`, `{{stroke}}`, `{{border}}`, `{{text}}`, `{{muted}}`, `{{white}}`.
   - **NO `<script>` or `<foreignObject>`**. Keep paths clean, minimal, and crisp at small print sizes.
   - If the brick has optional short text, use `{{label|Default}}` placeholder tokens.
2. Write `<LIBRARY_DIR>/static/<brick_id>.meta.json` matching `schemas/brick.schema.json`:
   - Accurate `ports` (`left`, `right`, `top`, `bottom`, etc.) in normalized `[0..1, 0..1]` coordinates aligned precisely to the outer stroke edge.
   - Rich `tags`, `category`, `domains`, and `defaultSize`.

### B. Authoring a Custom Parametric Brick (`HARVEST_PARAMETRIC`)
1. Write `<LIBRARY_DIR>/parametric/custom/<brick_id>.py`:
   - Export `def generate(w: float, h: float, params: dict, theme: dict[str, str]) -> tuple[str, dict[str, list[float]]]:`
   - Draw directly in exact `(w, h)` pixel space so strokes (`1.2–2.0px`), corner radii, and font sizes never distort when the user resizes the brick.
   - Return `(standalone_svg_string, normalized_ports_dict)`.
   - Use `common.py` helpers (`esc`, `lighten`, `darken`, `mix_hex`) for harmonious shading.
2. Write `<LIBRARY_DIR>/parametric/<brick_id>.meta.json` with `"kind": "parametric"`, `"generator": "custom/<brick_id>"`, `paramsSchema`, and `ports`.

---

## Step 3: Validate, Register & Visual QA Each New Brick

For every newly created brick:
1. Run:
   ```bash
   uv run --with resvg-py --with Pillow python "<SKILL_ROOT>/scripts/register_brick.py" \
     "<LIBRARY_DIR>/<static|parametric>/<brick_id>.meta.json" \
     --preview-png "local-outputs/<project>/qa/<brick_id>_ports.png"
   ```
2. Inspect `<brick_id>_ports.png` with `read_file`:
   - Verify crisp geometry, balanced stroke weight, no clipped curves/text.
   - Verify the red anchor port dots sit cleanly on the true visual attachment edges.
   - Test theme portability mentally (or render once with `--theme nature_teal`) to confirm no leftover hardcoded colors.
3. If any issue is spotted, fix the SVG/generator and re-run `register_brick.py` until clean.

---

## Step 4: Optional Round-Trip Reassembly Proof

If the user wants to verify that the extracted bricks can reconstruct the original figure, immediately transition to [workflows/03-assemble-verify.md](03-assemble-verify.md) and compose `assembly.json` using ONLY bricks from `registry.json`!
