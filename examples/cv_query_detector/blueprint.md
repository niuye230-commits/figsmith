# Example 1: Sparse Cross-Scale Query Detector (CVPR Double-Column)

- **Adopted Spec**: `cvf_det_001` (`style-guides/cvpr-vision.md`)
- **Canvas / Physical Width**: `1600 x 720` (CVPR double-column ~`174 mm`, aspect `2.22:1`)
- **Palette**: CVF Slate-Cobalt (`#1B4F72`, `#2E86AB`) + Burnt Coral novelty spotlight (`#D95D39`) + Warm Amber training-only supervision zone (`#D97706`)
- **Arrow Semantics**: Solid arrows = Inference forward pass; Dashed amber arrows = Training-only bipartite supervision.

## Zone-by-Zone Map
1. **Left Input & Backbone Zone**: Vector schematic RGB input (`H x W x 3`) -> Multi-Scale Backbone (`ResNet / Swin`) -> 3-level Feature Pyramid (`P3`, `P4`, `P5`).
2. **Center-Right Novelty Spotlight (Ours)**: **Sparse Cross-Scale Query Decoder** highlighted in subtle coral gradient, taking learnable object queries `Q1..QN` and multi-scale pyramid features via cross-attention.
3. **Far-Right Prediction Head**: Parallel `Class Head` & `Box Regression Head` producing final detections (`{c_i, b_i}`).
4. **Bottom Dashed Training-Only Zone**: `Hungarian Bipartite Matching` against Ground Truth -> Total Objective `L_total = L_cls + lambda_1 L_L1 + lambda_2 L_GIoU`.
