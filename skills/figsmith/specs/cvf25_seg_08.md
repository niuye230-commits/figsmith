# Spec `cvf25_seg_08`: Self-Supervised Segment-Based Feature Rectification for Semantic Segmentation

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~3.09:1)
- **Domains**: `cv`, `computer-vision`, `segmentation`, `semantic-segmentation`, `sam`
- **Visual Inspiration Reference**: *CoralSRT: Revisiting Coral Reef Semantic Segmentation by Feature Rectification via Self-supervised Guidance* (ICCV2025, Fig.3)

## 1. Functional Role
Wide visual explanation of segment-based feature rectification for complex domain semantic segmentation (coral reefs), pairing an end-to-end frozen foundation-model feature extraction & rectification pipeline (left) with a concrete visual intuition panel `How CoralSRT works` (right).

## 2. Layout Skeleton
Wide 68% : 32% horizontal layout on a soft warm-parchment rounded card. Left side stacks upper `feature extraction` (`SAM / DINOv2` frozen stack -> `CoralSRT` rectification -> `L2 norm`) over lower `segment generation` (`models / humans` -> masks `m_i`), with a bottom-right `Frozen / Trainable` key. Right gray panel directly contrasts occluded vs. rectified feature distances side-by-side (`0.17 / 0.18 / 0.247` -> `0.08 / 0.08 / 0.01`).

## 3. Color Palette & Typography
- **Primary**: `#1B928A`, `#7BCC8C`
- **Accent**: `#E69F00`, `#D95D39`
- **Neutral**: `#FAF5E8`, `#E5DFD0`, `#1E293B`
- **Styling & Typography Notes**: Distinctive editorial warmth: soft cream canvas (`#FAF5E8`) paired with emerald-teal (`#1B928A`, `#7BCC8C`) for feature maps/masks and golden-amber (`#E69F00`) for the single trainable rectification module.

## 4. Core Visual Primitives
`warm-parchment-stage-backdrop` (soft cream background reducing starkness around dark photos), `foundation-model-selector-stack` (vertical stacked pill list of interchangeable frozen encoders), `occlusion-distance-comparison-panel` (before/after quantitative distance callouts).
