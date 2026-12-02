---
name: figbricks
description: >-
  Modular SVG component factory and declarative assembler for scientific paper
  figures. Analyzes any scientific figure to decompose and extract reusable,
  themeable SVG modules (both static theme-tokenized SVGs and distortion-free
  parametric Python SVG generators) with named anchor ports, indexes them in a
  searchable local brick library, and assembles complete publication-grade
  editable SVG/PNG figures (plus optional FigSmith scene.json v1 for PPTX/Figma)
  by wiring bricks together. Use when asked to extract reusable SVG modules from
  a paper figure, build a scientific diagram component library, customize/theme
  a diagram brick, or assemble a scientific figure from reusable SVG modules.
license: MIT
metadata:
  author: figbricks
  version: "0.1.0"
  domains: cv,ml,science
---

# FigBricks — Reusable Scientific SVG Module Factory & Figure Assembler

Resolve `SKILL_ROOT` as the directory containing this `SKILL.md`.
- Core SVG scripts (`search_bricks.py`, `add_svg_brick.py`, `build_gallery.py`, `register_brick.py`, `render_brick.py`, `assemble_figure.py`, `assembly_to_scene.py`, `render_catalog.py` without `--out-png`) run with stdlib `python3` only — zero external API keys, zero pip installs needed.
- **Standalone Asset Library vs. Suite Role Boundary**:
  - **When used standalone (or for single-brick / library tasks)**: Use `figbricks` directly to extract reusable SVG modules from a paper figure, browse/search the 46-brick catalog (`docs/index.html` / `search_bricks.py`), customize/theme individual SVG bricks, import custom `.svg` files, or assemble quick standalone SVGs.
  - **When installed alongside `figsmith` for full paper figures (PPTX / Figma / multi-panel blueprints)**: Let **`figsmith` act as the Orchestrator** (reference style retrieval, 1-card Blueprint Gate, Track 1 `assembly.json` SSOT, `--target-width` scene scaling, Mode 4 export, and 1 unified Visual Critic loop — skipping duplicate QA loops).
- When rendering PNG previews (`--out-png` / `--preview-png`), run with `uv run --with resvg-py --with Pillow python "<SKILL_ROOT>/scripts/..."` (or an active venv containing `resvg_py` and `PIL`).
- Store per-figure working outputs (`assembly.json`, assembled `.svg`/`.png`, exported `scene.json`) in the user's current workspace under `local-outputs/<project-id>/`.
- **Dual-Layer Brick Library (Never Mutate `SKILL_ROOT`)**:
  - **Built-in Read-Only Library**: `SKILL_ROOT/library/` (ships with `figsmith` suite; 32 Atoms + 14 Composites).
  - **Writable User Overlay Library**: **`~/.cache/figsmith/user_bricks/`** (override via `FIGBRICKS_USER_LIBRARY` or `--user-library`). Always write newly harvested atoms (`static/`, `parametric/`, `parametric/custom/`) and composite recipes (`composites/`) here so `--force` upgrades never overwrite user-created bricks! All CLI scripts automatically merge Built-in + User Overlay (user bricks take precedence on same ID).

---

## Core Design Principles (Non-Negotiable)

1. **Two-Tier Atomic Architecture (最小原子 + 组合参考)**:
   - **Layer 1 — Atoms (`library/static/` + `library/parametric/`)**: Strictly minimal, indivisible visual primitives (single `rect_block`, single directional `trapezoid_block`, single `cuboid_3d`, `matrix_grid`, `stacked_frame`, `loss_badge`, `data_slot`, operators `op_add`/`op_sub`/`op_mul`, status badges, device icons).
   - **Layer 2 — Composites / Reference Recipes (`library/composites/*.composite.json`)**: Any multi-element recurring pattern (e.g. `lora_bottleneck` = 2 `trapezoid_block` + arrow + dashed box; `feature_pyramid` = 4 `rect_block`; `conv_bn_pair` = 2 vertical `rect_block`; `tensor_stack_3d` = 4 `cuboid_3d`; `ot_matrix_pair` = 2 `matrix_grid` + `icon_block_arrow`) MUST be saved as a declarative `.composite.json` recipe referencing Layer-1 Atoms — NEVER hardcoded as a monolithic Python/SVG blob!
   - When `assemble_figure.py` compiles a figure referencing a Composite, it **automatically expands the composite into its independent atomic bricks + internal connectors**, so you get BOTH 1-line reusable reference recipes AND 100% atomic editability in SVG / PPTX / Figma!
2. **Search Before Drawing (Zero Redundant Bricks)**: Always run `scripts/search_bricks.py` (`--tier atom` or `--tier composite`) before creating a new module. Reuse existing atoms or composites via theme overrides and parameters whenever possible.
3. **De-Paperize Every Extracted Module**: Never hardcode one paper's specific color hexes or narrow model names into a library brick. Static atoms MUST use semantic theme tokens (`{{primary}}`, `{{primary_light}}`, `{{accent}}`, `{{accent_light}}`, `{{surface}}`, `{{stroke}}`, `{{text}}`, `{{muted}}`, `{{white}}`).
4. **Named Anchor Ports on Every Brick**: Every atom and composite defines normalized `[u, v]` anchor `ports` (`left`, `right`, `top`, `bottom`, etc.) so connectors snap accurately without manual pixel guessing.
5. **Namespace-Safe Assembly & Visual Self-Critique**: Always compile multi-brick figures through `scripts/assemble_figure.py` and visually inspect rendered PNG previews with `read_file` before delivering.

---

## Mode Router (Load Only the Needed Workflow)

| Mode | Trigger Examples | Workflow Guide |
| :--- | :--- | :--- |
| **Mode 1: Decompose & Harvest (拆图抽模块入库)** | "拆解这张科研图里的通用小模块", "提取里面的 SVG 组件入库", "decompose this figure into reusable bricks" | [workflows/01-decompose-harvest.md](workflows/01-decompose-harvest.md) |
| **Mode 2: Search & Instantiate (检索与换肤定制)** | "查看模块库里有哪些组件", "生成一个 6 层的绿色 3D 特征图 SVG", "render catalog" | [workflows/02-search-instantiate.md](workflows/02-search-instantiate.md) |
| **Mode 3: Assemble & Reconstruct (拼装整图 / 还原配图)** | "用这些模块组装回这张科研图", "用模块库拼一个双分支架构图", "export assembly to figsmith scene.json" | [workflows/03-assemble-verify.md](workflows/03-assemble-verify.md) |

---

## Quick CLI Reference

```bash
# 1. Search available bricks
python3 "<SKILL_ROOT>/scripts/search_bricks.py" -q "tensor encoder"
python3 "<SKILL_ROOT>/scripts/search_bricks.py" --show tensor_stack_3d

# 2. Render full visual catalog of the library
uv run --with resvg-py --with Pillow python "<SKILL_ROOT>/scripts/render_catalog.py" \
  --out-svg local-outputs/catalog.svg --out-png local-outputs/catalog.png

# 3. Validate & register a newly harvested brick (+ port QA preview)
uv run --with resvg-py --with Pillow python "<SKILL_ROOT>/scripts/register_brick.py" \
  "<LIBRARY_DIR>/static/<brick_id>.meta.json" \
  --preview-png local-outputs/qa/<brick_id>_ports.png

# 4. Instantiate a single brick with custom theme & params
uv run --with resvg-py --with Pillow python "<SKILL_ROOT>/scripts/render_brick.py" \
  tensor_stack_3d --theme nature_teal --params '{"layers":6,"label":"F_enc","dim":"H/4 x W/4"}' \
  --out-svg local-outputs/tensor.svg --out-png local-outputs/tensor.png

# 5. Assemble a complete figure from assembly.json
uv run --with resvg-py --with Pillow python "<SKILL_ROOT>/scripts/assemble_figure.py" \
  local-outputs/<project>/assembly.json \
  --out-svg local-outputs/<project>/figure.svg \
  --out-png local-outputs/<project>/figure.png

# 6. Import your own custom .svg file in one command (+ auto-tokenize & rebuild HTML gallery)
python3 "<SKILL_ROOT>/scripts/add_svg_brick.py" path/to/my_sensor.svg \
  --id my_lidar_sensor --category science_device --tags "lidar,3d,sensor" \
  --auto-tokenize --rebuild-gallery

# 7. Rebuild standalone interactive HTML gallery (works offline via file:// or GitHub Pages)
python3 "<SKILL_ROOT>/scripts/build_gallery.py" --out-html docs/index.html

# 8. Optional: Export assembly.json -> FigSmith scene.json v1 (for PPTX / Figma, with optional uniform canvas scaling)
python3 "<SKILL_ROOT>/scripts/assembly_to_scene.py" \
  local-outputs/<project>/assembly.json \
  --target-width 1600 \
  --out-scene local-outputs/<project>/scene.json
```

---

## Available Theme Presets (`themes/presets.json`)

- `cvpr_blue` — Clean academic blue & warm amber highlight (default)
- `neurips_slate` — Indigo & coral contrast
- `nature_teal` — Crisp teal & terracotta
- `warm_terracotta` — Terracotta & sage green
- `mono_print` — High-contrast grayscale print-safe

Any assembly can also define named `palettes` (e.g., `branch_a`, `branch_b`, `supervision`) to color different sub-pipelines harmonically while keeping every brick 100% generic.
