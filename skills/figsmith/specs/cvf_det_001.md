# Spec `cvf_det_001`: Query-Based Object Detector Pipeline Overview

- **Venue / Fit**: CVPR / ICCV double-column (`1600 x 740`, aspect ~2.16:1)
- **Domains**: `computer-vision`, `object-detection`

## 1. Functional Role
Main methodology overview (`pipeline_overview`) explaining an end-to-end
object detection framework: input RGB image -> multi-scale backbone & neck ->
query-based cross-attention decoder -> bipartite matching / box-class heads,
with training-only supervision clearly separated from inference.

## 2. Layout Skeleton
- **Primary Flow**: Strict left-to-right horizontal backbone across 4 columns
  (width ratio `14% : 24% : 38% : 24%`).
- **Two-Tier Partition**: Upper 72% houses the solid-arrow inference path;
  lower 28% is a dashed container (`dash: "6 4"`, tint `#FFF7ED`) holding
  training-only supervision (`Hungarian Matching`, `L_cls + L_L1 + L_GIoU`).
- **Routing**: Strictly orthogonal connectors (`90°` elbows) between stages;
  curved or diagonal arrows only inside the multi-scale feature pyramid.

## 3. Color Palette & Typography
- **Primary**: `#1B4F72` (deep cobalt border/header), `#2E86AB` (encoder blocks)
- **Accent (Proposed Novelty)**: `#D95D39` border + `#FFF3EE` fill for the novel
  query refinement block so reviewers spot the contribution instantly.
- **Neutral**: `#F8FAFC` stage canvas, `#E2E8F0` baseline cards, `#1E293B` ink.
- **Typography**: `Arial` (`Bold` 20px stage headers, `Bold` 18px modules,
  `Regular` 16px tensor shapes & loss annotations).

## 4. Core Visual Primitives
- `real-rgb-crop`: Input photo on far left + output detection bbox overlay on far right
- `feature-pyramid`: 3 stacked shrinking 3D-slanted rectangles (`P3`, `P4`, `P5`)
- `query-token-strip`: Vertical stack of N small rounded pills representing object queries
- `dashed-loss-zone`: Bottom training-only container with dashed supervision arrows
- `legend-strip`: Compact top-right key distinguishing `Inference (solid)` vs `Training (dashed)`
