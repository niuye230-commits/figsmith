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
  rendering, and native PPTX compilation. Optional: Figma MCP + paper-figure-to-figma
  for Figma canvas writes; LibreOffice for native PPTX visual preview.
metadata:
  author: figsmith-contributors
  version: "0.1.0"
  domains: cv,ml
---

# FigSmith — Academic Figure Studio (Zero-API-Key)

Resolve `SKILL_ROOT` as the directory containing this `SKILL.md`, regardless of
the current working directory. Store per-task working outputs in the user's
current workspace under `local-outputs/<project-id>/` and never mutate files
inside `SKILL_ROOT`.

## Python Runtime Convention (Zero Global Pollution)

- **Stdlib-only scripts** (`search_refs.py`, `validate_scene.py`, `scene_to_svg.py`):
  run directly with `python3`.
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
   loss symbol, and module name MUST come from the user's paper text or explicit
   instructions. Never invent metrics, hyperparameters, or fake experimental
   numbers.
3. **Blueprint Gate Before Rendering**: Always present a concise textual
   blueprint and wait for user confirmation before generating proposals or
   compiling final artwork (unless the user explicitly says to skip approval).
4. **Unified Scene IR (`scene.json` v1)**: All editable deliverables (Figma,
   native `.pptx`, publication `.svg`/`.png`) compile from a single validated
   `scene.json` matching [schemas/scene.v1.schema.json](schemas/scene.v1.schema.json)
   (100% compatible with `paper-figure-to-figma` v1).
5. **Progressive Disclosure & Token Discipline**: Never read full registry JSON
   files directly into context. Use `scripts/search_refs.py` to filter Top-K
   candidates first, then read only the selected `specs/*.md` cards (max 2
   reference images in visual context at once).

---

## Mode Router (Load Only the Needed Workflow)

Determine which mode matches the user's request and read its workflow guide
before executing:

| Mode | Trigger Examples | Workflow Guide |
| :--- | :--- | :--- |
| **Mode 1: Ingest (收录分类)** | "入库这张参考图", "archive this figure", "提取这张图的配色和骨架" | [workflows/01-ingest.md](workflows/01-ingest.md) |
| **Mode 2: Retrieve (参考检索)** | "帮我设计 CVPR 风格的检测总览图", "找个 NeurIPS 架构参考" | [workflows/02-retrieve.md](workflows/02-retrieve.md) |
| **Mode 3: Blueprint (蓝图设计)** | "根据这段方法论规划 Figure 2 结构", "把方案改一下再出图" | [workflows/03-blueprint.md](workflows/03-blueprint.md) |
| **Mode 4a: Render Figma** | "转成可编辑 Figma", "写入我的 Figma 画布" | [workflows/04-render-figma.md](workflows/04-render-figma.md) |
| **Mode 4b: Render PPTX** | "导出原生可编辑 PPTX", "做成 PPT 方便我微调" | [workflows/04-render-pptx.md](workflows/04-render-pptx.md) |
| **Mode 4c: Render SVG/PNG** | "导出高清 SVG/600DPI PNG", "给一个矢量预览" | [workflows/04-render-svg.md](workflows/04-render-svg.md) |
| **Visual Critic (双尺度自检)** | Mandatory after every Mode 4 export | [workflows/05-visual-critic.md](workflows/05-visual-critic.md) |

---

## Adaptive Multi-Host Capability Routing

Do NOT assume the host name statically; probe available capabilities at runtime:

### 1. Optional Concept Exploration (Raster Proposal vs. Direct Vector)
- **Antigravity** (native `generate_image` / `image-generator` available) or
  **OpenAI Codex** (native `$imagegen` available):
  - When the user wants 2–3 aesthetic layout explorations before vectorizing,
    generate raster concept proposals grounded in the approved Blueprint and
    selected `specs/*.md`.
  - Treat raster proposals strictly as **composition & styling guides**; never
    deliver a raster AI image with garbled text as the final paper figure.
    Always re-author every text label, formula, shape, and arrow cleanly in
    `scene.json`.
- **Claude Code / Desktop** (no native raster image generator) — OR when the
  user requests direct vector delivery in any host:
  - **Silently skip raster generation** with zero errors.
  - Compile the approved Blueprint directly into `scene.json` (or 2 lightweight
    layout variants rendered via `scripts/scene_to_svg.py` for quick selection).

### 2. Editable Delivery Backend Routing (On-Demand — Never Auto-Export All 3)
- **User Selects Target Format(s)**: Do **NOT** generate PNG/SVG, Figma, and
  PPTX all at once by default. Ask once in the Blueprint Gate (if not already
  specified in the user prompt) which specific output(s) the user wants:
  - **Native PPTX** (`workflows/04-render-pptx.md`)
  - **Figma Canvas** (`workflows/04-render-figma.md`)
  - **Image (High-DPI PNG + SVG)** (`workflows/04-render-svg.md`)
- Execute **only** the selected backend(s). (Internal QA preview PNGs in
  `preview/` are temporary Critic artifacts, not unsolicited final exports.)
- **Figma MCP connected** (`use_figma` available) + companion `paper-figure-to-figma`
  / `figma-use` installed:
  - Hand off the validated `scene.json` to the Figma execution path in
    [workflows/04-render-figma.md](workflows/04-render-figma.md).
- **Figma MCP unavailable** (only when user requested Figma):
  - Do NOT block. Deliver the validated `scene.json` + local SVG preview,
    explain the exact Figma connection step, and offer one-click PPTX export as
    an optional alternative.

### 3. Integrated Modular Authoring with Companion `figbricks` Suite
- `figsmith` ships with the companion **`figbricks`** skill (`installers/install.py` installs both together by default). Its library combines the read-only built-in catalog (**46+ modules**: 32 Layer-1 Atoms + 14 Layer-2 Composites) with the writable user overlay at **`~/.cache/figsmith/user_bricks/`** (never mutating `SKILL_ROOT`, surviving `--force` upgrades):
  1. **Mode 1 Ingest (Auto-Grow Library)**: When archiving a reference figure that contains a reusable visual primitive not yet in `figbricks`, extract it as a generic atom or composite into `~/.cache/figsmith/user_bricks/` via `figbricks/scripts/register_brick.py`.
  2. **Mode 3 → Scene IR Authoring**: Prefer assembling modular architecture diagrams from `figbricks` (`assembly.json` → `assemble_figure.py`) using the Mode 2–3 palette & layout skeleton. For any reusable gap, add the brick to `~/.cache/figsmith/user_bricks/` first; for one-off non-reusable shapes, use the `raw_svg` escape hatch.
  3. **Native-First Bridge to Mode 4 (PPTX / Figma / SVG)**: Run `figbricks/scripts/assembly_to_scene.py local-outputs/<project-id>/assembly.json --out-scene local-outputs/<project-id>/scene.json`. Standard `rect_block` boxes, text labels (with math `runs`), groups, and real `data_slot` images compile directly into **native editable PPTX/Figma shapes & textboxes**, while complex 3D/matrix/icon geometry compiles into crisp vector `svg` nodes.
  4. Continue seamlessly into `scripts/validate_scene.py` → Mode 4 Export → Visual Critic (`workflows/05-visual-critic.md`).
- **If `figbricks` is not installed** (e.g., `--without-bricks`): silently fall back to direct `scene.json` authoring with zero errors.

---

## Standard End-to-End Pipeline Summary

```text
User Method / Goal
   │
   ▼
[Mode 2: Retrieve]  scripts/search_refs.py  ──►  Read Top 1–2 specs/*.md + style-guides/*.md
   │
   ▼
[Mode 3: Blueprint] Fact-check symbols/dims ──►  Textual Blueprint ──► USER APPROVAL GATE
   │
   ├─► (Optional, Antigravity/Codex) 2–3 Raster Proposals ──► User Picks Layout
   │
   ▼
[Scene IR Authoring] (Preferred if figbricks installed) assembly.json ──► assembly_to_scene.py ──► scene.json (v1)
   │                 (Fallback) Author local-outputs/<project-id>/scene.json (v1) directly
   │                 Run scripts/validate_scene.py (Schema + Text Overflow + SVG Audit)
   ▼
[Mode 4: Export]    Figma MCP  |  scripts/scene_to_pptx.py  |  scripts/scene_to_svg.py
   │
   ▼
[Visual Critic]     Whole-figure + cropped detail PNG inspection (max 3 auto-fix loops)
   │
   ▼
Deliver verified editable artifact + summary of editability & remaining checks
```
