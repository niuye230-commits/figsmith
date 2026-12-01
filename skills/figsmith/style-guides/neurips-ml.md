# NeurIPS / ICML / ICLR Visual Style Guide (`neurips_sans`)

Original publication design guide synthesized for Machine Learning papers
(foundation architectures, training/alignment protocols, diffusion/flow models,
agentic loops, representation geometry, benchmarks).

## 1. Physical Dimensions & Column Budgeting

- **NeurIPS / ICLR single-column full text-width**: ~`139.7 mm` (`5.5 in`).
  Recommended `scene.json` canvas: `1400 x 620` to `1400 x 780` (aspect ~`1.8–2.2:1`).
- **ICML double-column**: ~`171 mm` (`6.75 in`) wide (`1600 x 740`), or
  single-column ~`82.5 mm` (`840 x 760`).
- **Compactness Rule**: Because NeurIPS text width is narrower than CVPR,
  keep text labels ultra-concise (2–4 words per box), use clean symbol badges
  (`+`, `x`, `Concat`, `Norm`) and show exact tensor shapes in muted gray (`#64748B`).

## 2. Structural & Visual Idioms of Top ML Figures

- **Modular Vertical / Horizontal Residual Streams**: Clearly distinguish the
  skip-connection highway from nonlinear transformation blocks (`Attn`, `MLP`,
  `SSM`) using crisp orthogonal connectors and circular operator badges (`⊕`, `⊗`).
- **Frozen vs. Trainable Visual Language**: Use a consistent tiny legend at top-right
  (e.g., cool slate + snowflake/lock badge = Frozen; warm amber/terracotta tint
  + flame/solid border = Trainable) so readers parse training dynamics in 2 seconds.
- **Multi-Stage Protocol Split Panels**: For Pretraining -> SFT -> RLHF/DPO or
  Teacher -> Student pipelines, divide canvas into numbered shaded panels
  (`(a) Stage 1: ...`, `(b) Stage 2: ...`) separated by clear vertical gaps or
  soft neutral backdrops (`#F8FAFC`).
- **Iterative / Trajectory Diagrams**: For diffusion, flow matching, or agentic
  loops, show an explicit progression axis (`t = T -> ... -> 0`) or clean
  counter-clockwise cycle with distinct color coding per role (Environment,
  Policy, Verifier).

## 3. Recommended High-Restraint ML Palettes

| Palette Name | Primary Structural | Highlight / Trainable | Secondary / Target | Neutral Surfaces & Borders |
| :--- | :--- | :--- | :--- | :--- |
| **NeurIPS Pastel-Ink** | `#2B5B84`, `#5B8DBE` | `#D97706` (Amber) | `#0D9488` (Teal) | `#F8FAFC`, `#E2E8F0`, `#334155` |
| **ICML Plum-Sage** | `#4C3B78`, `#7C6BA8` | `#C85A32` (Terracotta) | `#2F855A` (Forest) | `#F9F8FC`, `#DDD6FE`, `#475569` |
| **Editorial Mono-Blue** | `#0F172A`, `#334155` | `#1D4ED8` (Cobalt) | `#059669` (Emerald) | `#FFFFFF`, `#F1F5F9`, `#94A3B8` |

## 4. Typography & Notation Discipline

- **Font Stack**: `Arial` / `Helvetica` for UI/diagram labels; use `Italic` runs
  for math variables (`x_t`, `z`, `L_DPO`) and true subscript/superscript `runs`
  in `scene.json` instead of raw ASCII underscores whenever possible.
- **Line & Whitespace Ratio**: Maintain at least 20–25% clean breathing whitespace.
  Keep card fills low-saturation pastel (`L > 90%`) with darker matching borders
  so black/charcoal text (`#1E293B`) always exceeds WCAG AA contrast.
