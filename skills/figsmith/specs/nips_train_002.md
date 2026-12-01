# Spec `nips_train_002`: Two-Stage Pretraining & Alignment / RLHF Protocol

- **Venue / Fit**: NeurIPS / ICML full text-width (`1440 x 660`, aspect ~2.18:1)
- **Domains**: `machine-learning`, `alignment`, `rlhf`, `post-training`

## 1. Functional Role
Multi-stage training protocol (`training_protocol`, `pipeline_overview`)
explaining how models transition across sequential optimization phases
(e.g., SFT -> Reward Modeling -> Policy Optimization / DPO / GRPO) while
clearly distinguishing frozen reference policies from updated parameters.

## 2. Layout Skeleton
- **Split-Stage Columns**: Two or three equal-height vertical stage cards
  placed side-by-side (`(a) Stage 1: SFT`, `(b) Stage 2: Preference Optimization`)
  linked by thick horizontal checkpoint handoff arrows (`pi_SFT -> pi_theta`).
- **Internal Consistency**: Every stage follows identical vertical rhythm:
  Top = Data Input (`Prompt + Response pairs`), Middle = Model Cards (Policy vs
  Frozen Ref), Bottom = Objective Formula pill (`L_DPO`, `KL Penalty`).
- **Global Legend**: Top-right horizontal strip encoding `Frozen`, `Trainable`,
  and `Gradient Flow (dashed)`.

## 3. Color Palette & Typography
- **Primary**: `#4C3B78` (policy model), `#2F855A` (reward / verifier signal)
- **Accent**: `#C85A32` (trainable policy highlight & optimization loss pills)
- **Neutral**: `#F9F8FC` stage background, `#E2E8F0` frozen reference model, `#1E293B` text.
- **Typography**: `Arial` (`Bold` 19px stage banners, `Bold` 17px model boxes,
  `Italic` 16px math symbols `pi_theta`, `pi_ref`, `beta D_KL` with real subscripts).

## 4. Core Visual Primitives
- `stage-panel-cards`: Soft-tinted rounded stage columns with bold top headers
- `frozen-trainable-badges`: Crisp icon/pill markers on each model block
- `checkpoint-handoff-arrow`: Thick block arrow bridging Stage 1 output to Stage 2 init
- `loss-objective-pill`: Rounded bottom callout holding verified loss term
- `dashed-gradient-loop`: Dashed curved/orthogonal arrow feeding loss back to trainable block
