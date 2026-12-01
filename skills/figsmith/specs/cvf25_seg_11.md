# Spec `cvf25_seg_11`: Two-Stage Semi-Supervised Instance Segmentation with SAM Structural Distillation

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~2.17:1)
- **Domains**: `cv`, `computer-vision`, `segmentation`, `instance-segmentation`, `sam`, `semi-supervised`
- **Visual Inspiration Reference**: *S4M: Boosting Semi-Supervised Instance Segmentation with SAM* (ICCV2025, Fig.2)

## 1. Functional Role
Clean two-stage semi-supervised instance segmentation protocol combining `Stage 1: Pre-train teacher` via SAM structural correlation distillation (left) with `Stage 2: Semi-supervised student` using SAM pseudo-label refinement and copy-paste augmentation (right).

## 2. Layout Skeleton
Crisp 36% : 64% horizontal split on pure white with zero heavy outer clutter. Stage 1 places labeled image `x_l` -> parallel `SAM` (lavender) and `Teacher` (light gray) -> visual correlation matrices `C_SAM` & `C_T` supervised by red `L_SD` & `L_lb` arrows. Stage 2 pairs top `Teacher -> SAM Pseudo-label Refinement` with bottom `Student` updated via vertical `EMA` arrow and augmented mixed images (`x_AB`, `x_BA`) supervised by red `L_ulb`.

## 3. Color Palette & Typography
- **Primary**: `#9B89C8`, `#7DA7D9`
- **Accent**: `#DC2626`, `#64748B`
- **Neutral**: `#FFFFFF`, `#F8FAFC`, `#1E293B`
- **Styling & Typography Notes**: Ultra-minimalist three-color discipline: soft lavender (`#9B89C8`) reserved exclusively for SAM modules and structural distillation, neutral light gray (`#F1F5F9` / `#64748B`) for Teacher/Student models, and sharp crimson (`#DC2626`) strictly for loss supervision arrows.

## 4. Core Visual Primitives
`correlation-matrix-heatmaps` (compact 4x4 pastel grid icons visualizing structural affinity), `ema-dashed-vertical-link` (subtle lavender dashed EMA arrow from Student to Teacher), `pseudo-label-refinement-box` (dashed container pairing mask predictions with SAM refinement).
