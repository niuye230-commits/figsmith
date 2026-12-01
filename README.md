# FigSmith

**Zero-API-key, cross-platform Agent Skill that turns your paper's Method section into publication-grade, natively editable PowerPoint (`.pptx`), Figma, or SVG/PNG figures.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-green.svg)](pyproject.toml)
[![Agent Skills Standard](https://img.shields.io/badge/Agent%20Skills-agentskills.io-purple.svg)](skills/figsmith/SKILL.md)
[![Built-in Style Cards](https://img.shields.io/badge/Visual%20Gene%20Cards-42%20CV%2FML-teal.svg)](skills/figsmith/registries/manifest.json)
[![Interactive Bricks Gallery](https://img.shields.io/badge/Live%20Gallery-46%20SVG%20Bricks-2563eb.svg)](https://niuye230-commits.github.io/figsmith/)

[English](README.md) | [简体中文](README_CN.md)

---

## Why FigSmith?

Most academic figure tools either require paid external `OPENAI_API_KEY` / `GOOGLE_API_KEY` billing or output flat, uneditable PNGs with garbled formula text.

**FigSmith** is built to be **Subscription-Native** and **Editable-First**:

- **Zero External API Keys**: Runs directly inside your existing **Antigravity**, **OpenAI Codex**, or **Claude Code** subscription. Your host agent is the Planner, Stylist, and Visual Critic.
- **42 Built-in Visual Gene Cards + 46 Modular SVG Bricks (Offline-Ready, < 1.5 MB Repo)**: Includes **12 CV/ML starter archetypes** + **30 CVPR/ICCV 2025 visual gene cards** alongside the bundled **[`figbricks`](skills/figbricks/SKILL.md) component suite** (**32 Layer-1 atomic primitives + 14 Layer-2 composite recipes**, with automatic user-overlay harvesting to `~/.cache/figsmith/user_bricks/`).
- **Pick Only the Format You Need**: Choose **Native PPTX**, **Figma**, or **High-DPI PNG/SVG** at the Blueprint Gate (no unwanted bloat exporting all three by default).
- **100% Natively Editable on macOS / Linux / Windows**:
  - **Cross-Platform `.pptx`**: Cards, dashed stages, textboxes (`<a:noAutofit/>`), subscript/superscript `runs`, and straight arrows compile to native PowerPoint DrawingML shapes; complex vectors embed losslessly via Microsoft `[MS-ODRAWXML]` `asvg:svgBlip` + 3x PNG fallback — **zero Windows/COM required**.
  - **Figma Native Canvas**: Scene IR v1 (`scene.json`) is 100% drop-in compatible with [`paper-figure-to-figma`](https://github.com/sidiangongyuan/paper-figure-to-figma) + official `figma-use` MCP.
  - **Publication SVG & PNG**: Clean standalone SVGs with automatic internal ID isolation and dual-scale Visual Critic QA.

---

## Showcase Examples (100% Original, Compiled from `scene.json`)

### 1. CVPR Double-Column Style — Sparse Cross-Scale Query Detector
> Gene card: `cvf_det_001` · Files: [blueprint.md](examples/cv_query_detector/blueprint.md) · [scene.json](examples/cv_query_detector/scene.json) · [figure.svg](examples/cv_query_detector/figure.svg) · [figure.pptx](examples/cv_query_detector/figure.pptx)

![CVPR Query Detector Example](examples/cv_query_detector/preview.png)

### 2. NeurIPS Full-Width Style — Two-Stage SFT & DPO Alignment Protocol
> Gene card: `nips_train_002` · Files: [blueprint.md](examples/ml_rlhf_protocol/blueprint.md) · [scene.json](examples/ml_rlhf_protocol/scene.json) · [figure.svg](examples/ml_rlhf_protocol/figure.svg) · [figure.pptx](examples/ml_rlhf_protocol/figure.pptx)

![NeurIPS SFT and DPO Protocol Example](examples/ml_rlhf_protocol/preview.png)

### 3. Bundled `figbricks` Modular SVG Component Library (46 Bricks)
> **Live Interactive Web Gallery**: **[https://niuye230-commits.github.io/figsmith/](https://niuye230-commits.github.io/figsmith/)** (search, switch 5 academic themes, copy/download crisp SVG, or preview custom uploads)
>
> **32 Layer-1 Atomic Primitives + 14 Layer-2 Composite Recipes**: [CATALOG.md](CATALOG.md) · [Static Preview](docs/catalog_preview.png) · [Local Offline HTML](docs/index.html)
>
> Missing primitives encountered during figure authoring or reference ingestion can be harvested cleanly into your persistent user overlay (`~/.cache/figsmith/user_bricks/`) without mutating built-in skill files.

---

## 60-Second Installation Guide

### Step 1: Clone the Repository

```bash
git clone https://github.com/niuye230-commits/figsmith.git
cd figsmith
```

### Step 2: Install the Skill into Your Host Agent (Zero Dependencies)

`installers/install.py` uses pure Python stdlib and never touches unrelated skills:

```bash
# 1. Preview what will be installed (dry-run, touches nothing)
python3 installers/install.py --target auto --scope global --dry-run

# 2. Install the full suite (figsmith + figbricks) globally for all detected hosts
python3 installers/install.py --target auto --scope global

# Optional: install only one skill from the suite
python3 installers/install.py --target auto --scope global --skill figsmith   # or --without-bricks
python3 installers/install.py --target auto --scope global --skill figbricks

# Or target a specific host:
python3 installers/install.py --target antigravity --scope global
python3 installers/install.py --target codex --scope global
python3 installers/install.py --target claude --scope global

# Or install only into a single paper workspace (project scope):
python3 installers/install.py --target all --scope project --project-dir /path/to/your-paper
```

> **Standard `agentskills.io` layout**: Also compatible with `npx skills add niuye230-commits/figsmith`.

### Step 3: Optional Python Runtime (for `.pptx` Export & Local PNG Preview)

Search (`search_refs.py`), static validation (`validate_scene.py`), and SVG compilation (`scene_to_svg.py`) work on built-in `python3` with zero dependencies.

For **native `.pptx` compilation** and **Visual Critic PNG previews**, make sure either [`uv`](https://docs.astral.sh/uv/) is installed (the skill will auto-run isolated `uv run --with ...` commands on demand), OR create a local venv once:

```bash
uv sync --extra render
# or: pip install -e ".[render]"
```

| Host Agent | Global Install Path | Project Install Path | How to Invoke |
| :--- | :--- | :--- | :--- |
| **Antigravity** | `~/.gemini/config/skills/figsmith` | `.agents/skills/figsmith` | Mention `figsmith` naturally in chat |
| **OpenAI Codex** | `~/.codex/skills/figsmith` | `.agents/skills/figsmith` | Type `$figsmith` or describe your figure |
| **Claude Code** | `~/.claude/skills/figsmith` | `.claude/skills/figsmith` | Type `/figsmith` or describe your figure |

---

## User Guide: Copy-Paste Prompt Cookbook

Start a new chat in **Antigravity**, **Codex**, or **Claude Code** inside your paper folder, and copy one of the prompts below:

### Recipe 1: Method Section -> Native Editable PowerPoint (`.pptx`)
> *"Use `figsmith` to design a **CVPR double-column overview figure** for my method below. Retrieve matching detection/query visual gene cards first, show me the textual blueprint for approval, and after I approve, **export only a native editable `.pptx`** with visual self-critique.*
> *[Paste your Method section / equations / tensor shapes here]"*

### Recipe 2: Fuse Two Built-in Style Cards -> Native Figma Canvas
> *"Use `figsmith` combining the macro-to-micro layout of `cvf25_det_04` (MI-DETR) with the palette and Frozen/Trainable legend of `cvf25_seg_02` (OmniSAM) for Figure 2 of my paper. Confirm the blueprint first, then **write directly to Figma**."*

### Recipe 3: Camera-Ready Vector SVG + High-DPI PNG Only
> *"Use `figsmith` to create a **NeurIPS full-width training protocol diagram** for our two-stage SFT + DPO pipeline. After blueprint approval, **export only `.svg` and 2x `.png`** (skip PPTX and Figma)."*

### Recipe 4: Ingest Your Own Favorite Paper Figure (Mode 1)
> *(Attach/drop a reference figure screenshot in chat)*
> *"Use `figsmith` Mode 1 to decompose this figure into a 4-dimension visual gene card and save it to my local reference library (`~/.cache/figsmith/`) so I can reuse its palette and skeleton later."*

### Recipe 5: Optional Concept Exploration (Antigravity / Codex Only)
> *"Use `figsmith` on this method. After I approve the blueprint, first generate **2 raster layout proposals** so I can pick the composition, then compile the chosen layout into a 100% editable `.pptx`."*
> *(In **Claude Code**, FigSmith automatically skips raster generation with zero errors and compiles directly to crisp SVG/PPTX/Figma.)*

---

## How the Workflow Works (Step by Step)

```mermaid
flowchart LR
    Input["Paper Method / Reference"] --> Retrieve["Mode 2: Retrieve<br/>search_refs.py (L0) -> Top 1–2 specs/*.md"]
    Retrieve --> Blueprint["Mode 3: Blueprint Gate<br/>Fact-Check + Pick 1 Output Format"]
    Blueprint --> Route{"Host Capability Probe"}
    Route -->|"Antigravity / Codex<br/>(Optional)"| Raster["2–3 Raster Layout Proposals<br/>generate_image / $imagegen"]
    Route -->|"Claude Code or<br/>Direct Vector"| SceneIR["Unified Scene IR v1<br/>scene.json + validate_scene.py"]
    Raster --> SceneIR
    SceneIR -->|"User picks PPTX"| PPTX["scene_to_pptx.py<br/>DrawingML + asvg:svgBlip"]
    SceneIR -->|"User picks Figma"| Figma["paper-figure-to-figma<br/>+ figma-use MCP"]
    SceneIR -->|"User picks Image"| SVG["scene_to_svg.py<br/>+ resvg-py PNG"]
    PPTX --> Critic["Dual-Scale Visual Critic<br/>Whole + Detail Crops (<=3 loops)"]
    Figma --> Critic
    SVG --> Critic
```

1. **L0–L2 Retrieval (Token-Frugal)**: The agent calls `scripts/search_refs.py` to filter candidates locally, then reads only the Top 1–2 concise `specs/*.md` (~350 tokens each) — never dumping raw JSON catalogs into your context window.
2. **Mandatory Blueprint Approval Gate**: Before drawing anything, the agent presents a structured textual blueprint listing exact paper symbols/dimensions, adopted palette/skeleton, and asks you to confirm **which single output format** (`PPTX`, `Figma`, or `Image`) you want.
3. **Unified Scene IR + Static Guard**: The agent writes `local-outputs/<project-id>/scene.json` and runs `scripts/validate_scene.py` to catch JSON errors, forbidden SVG tags, out-of-bounds subscript runs, and cross-platform text overflows (enforcing >=12% safety margin).
4. **On-Demand Compilation & Dual-Scale Visual Critic**: Only your chosen backend runs. Then `render_preview.py` + `crop_regions.py` generate a whole-figure render plus 2–4 enlarged detail crops so the host VLM visually audits arrows, formulas, and alignment (up to 3 auto-fix loops).

---

## Built-in Knowledge Base (42 Visual Gene Cards)

Every built-in card is a pure-text, MIT-licensed 4-dimension visual decomposition (**Functional Role · Layout Skeleton · Sampled Hex Palette & Typography · Core Visual Primitives**):

| Registry | Count | Coverage |
| :--- | :---: | :--- |
| `cvf` (`specs/cvf_*.md`) | 6 | Canonical CVPR/ICCV archetypes: Detector, Segmentation, VLM, 3D BEV, Single-Column Module Zoom-In, Qualitative ROI Comparison Grid |
| `neurips` (`specs/nips_*.md`) | 6 | Canonical NeurIPS/ICML archetypes: Transformer/SSM Block, SFT/RLHF Protocol, Diffusion/Flow Trajectory, Agentic Loop, Representation Geometry, Benchmark Funnel |
| `cvf_2025` (`specs/cvf25_*.md`) | **30** | **15 CVPR/ICCV 2025 Detection** cards (DETR, Semi-Supervised, Open-Vocab, Open-World, Oriented/Small/Remote-Sensing, RAW, Continual, 3D/Radar BEV) + **15 CVPR/ICCV 2025 Segmentation** cards (SAM/SAM 2, Panoramic, Referring Video, Continual, Open-Vocab CLIP, RGB-D, Medical 3D, Frequency/Satellite Weakly Supervised) |

You can also browse cards directly from your terminal:

```bash
# Search built-in CV detection/segmentation specs
python3 skills/figsmith/scripts/search_refs.py --domain cv --query "sam video memory decoder" --top 5

# Filter single-column module zoom-in styles
python3 skills/figsmith/scripts/search_refs.py --column-fit single --top 5

# Search any local reference libraries you synced to ~/.cache/figsmith/registries/
python3 skills/figsmith/scripts/search_refs.py --scope cache --query "segmentation" --top 5
```

---

## Direct CLI Reference (Power Users)

All scripts under `skills/figsmith/scripts/` can also be invoked standalone:

| Script | Purpose | Dependencies |
| :--- | :--- | :--- |
| `search_refs.py` | L0 multi-dimensional reference search (`--domain`, `--role`, `--venue`, `--query`, `--scope`) | Pure Python stdlib |
| `validate_scene.py` | Schema v1 + SVG security audit + CJK/Latin text overflow pre-check (`--strict`) | Pure Python stdlib |
| `scene_to_svg.py` | Compile `scene.json` -> standalone publication `.svg` with ID namespacing & `<tspan>` runs | Pure Python stdlib |
| `scene_to_pptx.py` | Compile `scene.json` -> cross-platform native `.pptx` (DrawingML + `asvg:svgBlip`) | `python-pptx`, `lxml`, `Pillow` (+ `resvg-py`) |
| `render_preview.py` | Tiered headless PNG renderer (LibreOffice native PPTX if available -> `resvg-py` SVG fallback) | `resvg-py`, `Pillow` (+ `pypdfium2`) |
| `crop_regions.py` | Auto-slice 2–4 enlarged detail crops for dual-scale Visual Critic QA | `Pillow` |

---

## FAQ & Troubleshooting

- **Do I need an `OPENAI_API_KEY` or `GOOGLE_API_KEY`?**
  No. FigSmith uses your existing Antigravity, Codex, or Claude subscription directly.
- **I don't have LibreOffice installed — can I still generate native `.pptx`?**
  Yes! `scene_to_pptx.py` needs zero Office/LibreOffice/COM runtime. During Visual Critic QA, `render_preview.py` automatically falls back to rendering the identical-source SVG via `resvg-py` (`qa_mode: "svg_proxy_only"`).
- **I don't have Figma MCP connected — will it fail?**
  No. You can choose `PPTX` or `Image` directly. If you ask for Figma without MCP connected, FigSmith still delivers your validated `scene.json` (ready for future Figma import) plus SVG preview and explains the exact Figma MCP setup step.
- **How do I update or uninstall FigSmith?**
  ```bash
  # Update installed copies after pulling new changes
  python3 installers/install.py --target auto --scope global --force

  # Clean uninstall (never touches other skills)
  python3 installers/install.py --target auto --scope global --uninstall
  ```
- **Why are third-party paper PNGs not committed inside this repository?**
  To keep the repo under 1 MB and strictly respect CVF/IEEE/NeurIPS author copyrights. Only original MIT-licensed analytical gene cards (`specs/*.md`) live in Git; any optional local reference images you collect stay isolated in `~/.cache/figsmith/`.

---

## Development & Tests

```bash
uv run --extra render --extra dev pytest -v
```

---

## Roadmap

- **`v0.1` (Current)**: 3-host standard Skill + **42 built-in CV/ML visual gene cards** + on-demand single-format routing + L0 `search_refs.py` + `validate_scene.py` + `scene_to_svg.py` + cross-platform native `scene_to_pptx.py` (`asvg:svgBlip`) + dual-scale Visual Critic + verified `paper-figure-to-figma` interop.
- **`v0.2`**: On-demand Research Figure Library (`研图`) SVG component lookup + publication statistical plot generator (Matplotlib/Seaborn) + Chinese grant (NSFC) typography & style pack.
- **`v1.0`**: Nature/Science & biomedical packs, GitHub Actions CI, and community visual gene card contribution guide.

---

## License & Attribution

All original code, schemas, style guides, and visual gene cards are licensed under the **MIT License** — see [LICENSE](LICENSE) and [ATTRIBUTION.md](ATTRIBUTION.md).
