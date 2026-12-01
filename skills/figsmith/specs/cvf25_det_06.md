# Spec `cvf25_det_06`: Fine-Grained MoE Supernet Expansion & Subnet Search for Open-Vocab DETR

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~2.63:1)
- **Domains**: `cv`, `computer-vision`, `object-detection`, `open-vocabulary`, `detr`
- **Visual Inspiration Reference**: *Dynamic-DINO: Fine-Grained Mixture of Experts Tuning for Real-time Open-Vocabulary Object Detection* (ICCV2025, Fig.2)

## 1. Functional Role
Architectural overview of fine-grained Mixture-of-Experts (MoE) tuning for real-time open-vocabulary detection, contrasting standard FFN pretraining against supernet expansion and router-driven subnet search.

## 2. Layout Skeleton
Three-column left-to-right progression (22% : 46% : 32%). Left column (`Pre-Training`) shows token sequence -> standard FFN -> diverse image patches; center column (`Supernet Expansion`) stacks top FFN-to-Expert fan-out above a clean `Granularity Decomposition` linear-weight slicing diagram; right column (`Subnet Search`) depicts Router selection (`Activated = 1 FFN`) specializing experts to distinct visual scenes.

## 3. Color Palette & Typography
- **Primary**: `#E89BAE`, `#7CB9C8`
- **Accent**: `#F2B84B`, `#D95D39`
- **Neutral**: `#FFFFFF`, `#F3F4F6`, `#1E293B`
- **Styling & Typography Notes**: Warm blush-rose (`#E89BAE`) marks original FFN weights, soft cyan-teal (`#7CB9C8`) denotes decomposed fine-grained experts (`E1..E2N`), and golden amber (`#F2B84B`) highlights the dynamic Router block on crisp white backgrounds.

## 4. Core Visual Primitives
`expert-expansion-fan` (one FFN block branching into horizontal row of `E1..E2N` pills), `matrix-slice-decomposition` (2x2 matrix blocks splitting into narrow vertical linear projections with exact dim labels `256`/`1024`/`2048`), `router-selection-gate` (amber router selecting top experts).
