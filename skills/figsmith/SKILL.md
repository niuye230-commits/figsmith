---
name: figsmith
description: >-
  Zero-API-key, cross-platform academic figure studio for CV and ML papers.
  Curates reference figure style cards, retrieves matching CVPR/ICCV/NeurIPS
  visual specs, drafts verified structural blueprints, and compiles publication-grade
  natively editable Figma layers, cross-platform PowerPoint (.pptx), and crisp
  SVG/PNG figures with visual self-critique. Use when asked to design a paper
  figure, ingest a reference diagram, or convert a figure proposal into editable
  PPTX, Figma, or SVG.
license: MIT
compatibility: >-
  Works in Antigravity, OpenAI Codex, and Claude Code without external LLM or
  image-generation API keys. Requires Python >=3.10 for local validation, SVG
  rendering, and native PPTX compilation. Optional: companion figbricks skill
  for modular SVG assembly; Figma MCP + paper-figure-to-figma for Figma canvas
  writes; LibreOffice for native PPTX visual preview.
metadata:
  author: figsmith-contributors
  version: "0.2.0"
  domains: cv,ml
---

# FigSmith — Academic Figure Studio (Zero-API-Key Orchestrator)

Resolve `SKILL_ROOT` as the directory containing this `SKILL.md`, regardless of
the current working directory. Store per-task working outputs in the user's
current workspace under `local-outputs/<project-id>/` and never mutate files
inside `SKILL_ROOT`.

> **Suite Role Boundary**: When both `figsmith` and `figbricks` are installed,
> **`figsmith` is the end-to-end figure Orchestrator** (handles all full-figure
> design, reference retrieval, blueprint approval, multi-format export, and
> Visual Critic QA), while **`figbricks` is the Modular Component Engine**
> (handles single-brick customization, library browsing/gallery, and reusable
> SVG harvesting).

## Python Runtime Convention (Zero Global Pollution)

- **Stdlib-only scripts** (`search_refs.py`, `validate_scene.py`, `scene_to_svg.py`,
  and `figbricks` `search_bricks.py`, `assembly_to_scene.py`, `assemble_figure.py`
  without `--out-png`): run directly with `python3`.
- **Export & preview scripts** (`scene_to_pptx.py`, `render_preview.py`,
  `crop_regions.py`, needing `python-pptx`, `resvg-py`, `Pillow`, `lxml`):
  prefer `$FIGSMITH_PYTHON` (if set) or an active venv that has `pptx`; otherwise
  run cleanly via `uv run --with python-pptx --with resvg-py --with Pillow --with lxml python "<SKILL_ROOT>/scripts/..."`
  (do not install packages globally without asking).

## Core Principles (Non-Negotiable)

1. **Subscription-Native (Zero External API Keys)**: Never ask the user for an
   `OPENAI_API_KEY`, `GOOGLE_API_KEY`, or external VLM endpoint. Use the active
   host model as Planner, Stylist, and Visual Critic.
2. **Scientific Faithfulness First**: Every label, equation, tensor dimension,
   loss symbol, and module name MUST come from the user's paper text, source
   image, or explicit instructions. Never invent metrics or hyperparameters.
3. **Single Consolidated Blueprint Gate**: Present ONE concise 5-line Decision
   Card + textual blueprint and wait for user approval before building artwork
   (unless the user explicitly says to skip approval). Never interrogate the user
   across multiple back-and-forth rounds for routine choices.
4. **Unified Scene IR (`scene.json` v1) & Single Source of Truth (SSOT)**: All
   editable deliverables (Figma, native `.pptx`, publication `.svg`/`.png`)
   compile from a validated `scene.json` matching
   [schemas/scene.v1.schema.json](schemas/scene.v1.schema.json) (100% compatible
   with `paper-figure-to-figma` v1).
   - **Track 1 (`figbricks`) SSOT = `assembly.json`**: fix any visual defect in
     `assembly.json`, re-run `assembly_to_scene.py`, and re-export — never hand-edit
     the generated `scene.json` out of sync.
   - **Track 2 (Direct IR) SSOT = `scene.json`**: edit `scene.json` directly.
5. **Progressive Disclosure & Token Discipline**: Never read full registry JSON
   files directly into context. Use `scripts/search_refs.py` to filter Top-K
   candidates first, then read only the selected `specs/*.md` cards (max 2
   reference images in visual context at once).

---

## Step 0: Deterministic 4-Entry Intent Router

Classify every user request into **exactly one** of these 4 entry points before
loading any workflow:

| Entry | User Intent & Trigger Examples | Exact Route |
| :--- | :--- | :--- |
| **Entry A: Design New Figure (Method → Figure)** | "帮我画一张 CVPR 方法总览图", "design Figure 2 from my method section" | [02-retrieve.md](workflows/02-retrieve.md) → [03-blueprint.md](workflows/03-blueprint.md) (1 Gate) → Build (Track 1/2/3) → Mode 4 Export → [05-visual-critic.md](workflows/05-visual-critic.md) |
| **Entry B: Convert Existing Image to Editable (Image/Sketch/Proposal → PPTX/Figma/SVG)** | "把这张草图/AI生图/旧图转成可编辑 Figma 或 PPTX", "vectorize this figure proposal" | **Skip Mode 2 Retrieve.** Inspect source image faithfully → Quick Confirmation (verify text/symbols, Build Track 1 vs 2, target format) → Build → Mode 4 Export → [05-visual-critic.md](workflows/05-visual-critic.md) |
| **Entry C: Ingest Reference / Harvest Bricks (参考图入库)** | "入库这张参考图", "archive this figure", "提取这张图的风格和积木" | [01-ingest.md](workflows/01-ingest.md) (4-dimension gene card → `~/.cache/figsmith/user_refs/` + reusable brick gaps → `~/.cache/figsmith/user_bricks/`) |
| **Entry D: Single-Brick / Library Ops (单件积木操作)** | "查积木库", "给我画一个绿色 6 层 3D 张量 SVG", "导入自定义 SVG 图标" | Delegate directly to companion **`figbricks`** skill (no `figsmith` retrieve/blueprint overhead). |

### Mode 4 Export Backends (On-Demand — Never Auto-Export All 3)

Ask once in the Blueprint Gate (if not already stated by the user) which target
format(s) to produce, and run **only** the selected backend(s):

| Selected Target | Workflow Guide |
| :--- | :--- |
| **Native PPTX** (`.pptx`) | [workflows/04-render-pptx.md](workflows/04-render-pptx.md) |
| **Figma Canvas** (via MCP) | [workflows/04-render-figma.md](workflows/04-render-figma.md) |
| **Image** (Publication `.svg` + High-DPI `.png`) | [workflows/04-render-svg.md](workflows/04-render-svg.md) |
| **Mandatory Post-Export QA** (1 unified loop, ≤ 3 fixes) | [workflows/05-visual-critic.md](workflows/05-visual-critic.md) |

---

## Deterministic 3-Track Build Engine Decision Matrix

Choose **exactly one** primary build track during [03-blueprint.md](workflows/03-blueprint.md)
(or Entry B inspection) and state it explicitly in the Blueprint Decision Card:

| Track | When to Choose (Strict Criteria) | Build Pipeline & SSOT |
| :--- | :--- | :--- |
| **Track 1: FigBricks Modular Assembly** *(Default Workhorse, ~75%)* | Companion `figbricks` is installed **AND** the figure is a modular architecture, pipeline overview, module zoom, or training protocol where built-in + user overlay bricks (`~/.cache/figsmith/user_bricks/`) cover **≥ 70%** of components. | Author `assembly.json` (**SSOT**) → bridge via `figbricks/scripts/assembly_to_scene.py --target-width <1600\|1400\|840> --out-scene scene.json` → `validate_scene.py` → Mode 4 Export. <br>• Reusable missing primitive: note in Gate & harvest to `~/.cache/figsmith/user_bricks/`. <br>• One-off bespoke shape: inline via `raw_svg` escape hatch (do not pollute library). |
| **Track 2: Direct Scene IR Authoring** *(Non-Modular Layouts, ~15%)* | Qualitative comparison grids (multi-image crops + zoom-ins), pure text/equation comparison tables, bespoke curved/gradient diagrams, brick coverage **< 50%**, or `figbricks` is not installed (`--without-bricks`). | Author `scene.json` (**SSOT**) directly → `validate_scene.py` → Mode 4 Export. |
| **Track 3: AI Raster Concept / Asset First** *(Opt-In Only, ~10%)* | **ONLY** when host has native image generation (`image-generator` / `generate_image` / `$imagegen`) **AND** at least one holds: <br>1. User explicitly asks for 2–3 aesthetic concept explorations first; <br>2. Figure requires realistic 3D scenes, Teaser artwork, embodied robotics, or physical illustrations. <br>*(On Claude Code or standard architecture diagrams, NEVER prompt for Track 3.)* | Two explicit modes: <br>• **Layout Exploration**: generate 2–3 raster concepts → user picks 1 → reconstruct 100% cleanly via **Track 1 or Track 2** (never ship garbled raster text). <br>• **Hybrid Illustration**: generate a **text-free** clean illustration → embed as `data_slot`/`image` asset → overlay native vector arrows & editable text via **Track 1 or Track 2**. |

---

## End-to-End Pipeline Diagram

```text
User Request
   ├─► Entry C (Ingest)       ──► 01-ingest.md ──► user_refs/ + user_bricks/ (Done)
   ├─► Entry D (Single Brick) ──► figbricks skill directly (Done)
   ├─► Entry B (Image → Edit) ──► Inspect Image ──► Quick Confirm ──────────┐
   └─► Entry A (New Figure)   ──► 02-retrieve.md (Auto Top-1 + 2 backups)   │
                                        │                                   │
                                        ▼                                   │
                                  03-blueprint.md (1 Consolidated 5-Line    │
                                   Decision Card + Textual Blueprint)       │
                                        │                                   ▼
                     ┌──────────────────┴───────────────────────────────────┤
                     ▼ (Track 1: Default)         ▼ (Track 2)        ▼ (Track 3: Opt-in)
             assembly.json (SSOT)         scene.json (SSOT)   Raster Concept / Text-Free Asset
                     │                            │                  │
        assembly_to_scene.py                      │           (User picks / embeds
        --target-width <W>                        │            then enters Track 1 or 2)
                     └──────────────► scene.json (v1) ◄──────────────┘
                                            │
                               scripts/validate_scene.py (0 errors)
                                            │
                     Only user-selected backend: PPTX | Figma | SVG+PNG
                                            │
                     1 Unified Visual Critic (05-visual-critic.md, ≤3 loops)
                     (Patches SSOT only: assembly.json for Track 1, scene.json for Track 2)
```
