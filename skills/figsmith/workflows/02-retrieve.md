# Mode 2: Retrieve (Zero-Token Filtering & 3-Tier Reference Selection)

Use this workflow for **Entry A (Design New Figure)** to select a publication-grade
layout and color contract without flooding context or interrogating the user.
*(Skip this workflow entirely for Entry B: Convert Existing Image to Editable.)*

## Who Picks the Reference? (3-Tier Policy)

Determine which tier applies before asking any question:

| Tier | User Input Situation | Exact Agent Action | Extra Turn? |
| :--- | :--- | :--- | :---: |
| **Tier 1: Explicit Reference** | User uploaded a reference image OR named a specific `spec_id` (e.g., "仿这张图的风格", "use `cvf_det_001`"). | **Adopt immediately.** Inspect the uploaded image (or read the named `specs/<id>.md`) and proceed straight to `03-blueprint.md`. Never pitch unsolicited alternatives. | **0 turns** |
| **Tier 2: Implicit Style (Default)** | User described method/venue/figure role without giving a reference image (e.g., "画一张 CVPR 目标检测方法总览图"). | Run `search_refs.py --top 5`, **auto-select Top-1** as the recommended default, and carry **2 concise one-line backup options** (noting layout/palette contrast, plus cached preview path if available) into the single **Blueprint Decision Card** in `03-blueprint.md`. | **0 extra turns** *(merged into Gate)* |
| **Tier 3: Explicit Style Exploration** | User explicitly asks to browse/choose reference styles first (e.g., "先给我看几个 CVPR 参考风格挑一下"). | Run `search_refs.py --top 5` and present **3 concrete style options** (ASCII layout skeleton + Hex palette description + best-fit rationale; show ≤ 2 cached local images if present). Wait for the user's pick before drafting the Blueprint. | **1 turn** |

---

## Token-Discipline Funnel (Mandatory)

1. **L0 — Script-Based Filtering (Zero Raw Registry Reading)**:
   - Do **NOT** read full `registries/*.json` files directly into context.
   - Run the lightweight search CLI (automatically searches built-in curated
     `specs/*.md` AND any local cached registries under `~/.cache/figsmith/registries/`):
     ```bash
     python3 "<SKILL_ROOT>/scripts/search_refs.py" \
       --domain cv \
       --role pipeline_overview \
       --query "<keywords from user method>" \
       --top 5
     ```
     Use `--source paperbanana_local` or `--scope cache` when specifically
     searching locally cached reference images, or `--scope builtin` for
     curated 4-dimension `specs/*.md` only.
   - Inspect only the compact Top-5 summary returned by the script.

2. **L1 — Read Style Guide + Selected Spec Card(s)**:
   - Load the matching domain style guide:
     - CV tasks (detection, segmentation, 3D, VLM, qualitative grids): `style-guides/cvpr-vision.md`
     - ML tasks (transformers, training protocols, diffusion, agents, benchmarks): `style-guides/neurips-ml.md`
   - Read **1–2** highest-scoring `specs/<id>.md` cards (or user-specified IDs).
   - If the user asks to fuse traits (e.g., "layout from `cvf_det_001`, palette
     from `nips_arch_001`"), explicitly record the trait mapping.

3. **L2 — Optional Visual Inspection (Hard Cap: Max 2 Images)**:
   - Only load local reference images if the user explicitly supplied them or
     has already cached them locally (`~/.cache/figsmith/user_refs/images/` or
     `paperbanana_local`).
   - Never pass more than **2 reference images** simultaneously into visual
     context.
   - If no local reference images exist, proceed seamlessly using the structured
     `specs/*.md` + `style-guides/*.md` — full fidelity never depends on
     external image downloads.

## Output of Mode 2 (Carry into `03-blueprint.md`)

- **Primary Reference**: chosen `spec_id` (or uploaded image) + rationale
- **2 One-Line Backups** *(for Tier 2)*: ID + layout/palette contrast so the user can swap in one reply if desired
- **Style Contract**: target venue & column fit (`single` vs `double`), adopted layout skeleton, Hex palette (`primary`, `accent`, `neutral`), font preset, and visual primitives
