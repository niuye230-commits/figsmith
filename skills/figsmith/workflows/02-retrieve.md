# Mode 2: Retrieve (Zero-Token Filtering & Reference Fusion)

Use this workflow to select publication-grade layout and styling references
without flooding the context window.

## Token-Discipline Funnel (Mandatory)

1. **L0 — Script-Based Filtering (Zero Raw Registry Reading)**:
   - Do **NOT** read full `registries/*.json` files directly into context.
   - Run the lightweight search CLI (automatically searches built-in curated
     `specs/*.md` AND any local cached registries synced under
     `~/.cache/figsmith/registries/`, e.g., shared PaperBanana / CVF image sets):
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

2. **L1 — Read Style Guide + Selected Spec Cards**:
   - Load the matching domain style guide:
     - CV tasks (detection, segmentation, 3D, VLM, qualitative grids):
       `style-guides/cvpr-vision.md`
     - ML tasks (transformers, training protocols, diffusion, agents, benchmarks):
       `style-guides/neurips-ml.md`
   - Read **1–2** highest-scoring `specs/<id>.md` cards (or user-specified IDs).
   - If the user asks to fuse traits (e.g., "layout from `cvf_det_001`, palette
     from `nips_arch_001`"), explicitly record the trait mapping.

3. **L2 — Optional Visual Inspection (Hard Cap: Max 2 Images)**:
   - Only load local reference images if the user explicitly supplied them or
     has already cached them locally.
   - Never pass more than **2 reference images** simultaneously into visual
     context.
   - If no reference images are cached, proceed seamlessly using the structured
     `specs/*.md` + `style-guides/*.md` — full fidelity does not depend on
     external downloads.

## Output of Mode 2

Carry a short **Style Contract** into [03-blueprint.md](03-blueprint.md):
- Chosen reference spec ID(s) and rationale
- Target venue & column fit (`single` vs `double`)
- Adopted layout skeleton, Hex palette (`primary`, `accent`, `neutral`), font preset,
  and visual primitives
