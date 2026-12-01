# Example 2: Two-Stage SFT & Preference Alignment Protocol (NeurIPS Full-Width)

- **Adopted Spec**: `nips_train_002` (`style-guides/neurips-ml.md`)
- **Canvas / Physical Width**: `1480 x 660` (NeurIPS full text-width ~`140 mm`, aspect `2.24:1`)
- **Palette**: ICML/NeurIPS Plum-Sage (`#4C3B78`, `#2F855A`) + Terracotta trainable spotlight (`#C85A32`) + Neutral cool slate for frozen reference policies (`#E2E8F0`)

## Zone-by-Zone Map
1. **Top-Right Global Legend**: `Trainable (warm terracotta border)` vs `Frozen (cool slate)` vs `Gradient Update (dashed)`.
2. **(a) Stage 1: Supervised Fine-Tuning (SFT)**: Instruction-response pairs `(x, y)` -> `Base Policy pi_0 (Trainable)` -> Cross-entropy loss `L_SFT` + dashed gradient update loop.
3. **Checkpoint Handoff Arrow**: Thick horizontal handoff `Init pi_theta, pi_ref <- pi_SFT` linking Stage 1 to Stage 2.
4. **(b) Stage 2: Direct Preference Optimization (DPO)**: Preference triplets `(x, y_w, y_l)` -> Parallel `Active Policy pi_theta (Trainable)` and `Reference Policy pi_ref (Frozen)` -> Implicit reward contrast & `L_DPO + beta D_KL` pill + dashed gradient loop updating ONLY `pi_theta`.
