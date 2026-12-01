# Spec `cvf25_seg_03`: Grounding-Guided Deformable Mask Decoder for Video Referring Segmentation

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~2.27:1)
- **Domains**: `cv`, `computer-vision`, `segmentation`, `video`, `referring-segmentation`
- **Visual Inspiration Reference**: *ReferDINO: Referring Video Object Segmentation with Visual Grounding Foundations* (ICCV2025, Fig.2)

## 1. Functional Role
Referring video object segmentation overview coupling a shared visual-text backbone with a bottom `Object-consistent Temporal Enhancer` (confidence-aware query pruning) and a top `Grounding-guided Deformable Mask Decoder`.

## 2. Layout Skeleton
Clean 2-zone composition (42% left video/backbone/matching : 58% right two-tier decoder). Bottom-left feeds stacked video frames + text caption into `Backbones & Cross-modal Encoder`; bottom-right refines queries `Q^t` through `Confidence-aware Query Pruning` (lavender); top-right runs `Grounding-guided Deformable Mask Decoder` (rose/coral) outputting `Box Head` and `Classification Head` -> `Instance Matching` -> top-left segmented video stack.

## 3. Color Palette & Typography
- **Primary**: `#5B9BD5`, `#D9777F`
- **Accent**: `#9B89C8`, `#F4C27F`
- **Neutral**: `#FFFFFF`, `#F8FAFC`, `#1E293B`
- **Styling & Typography Notes**: High-clarity pastel coding: rose-pink (`#D9777F`) for the novel deformable mask decoder, soft lavender (`#9B89C8`) for query pruning, sky-blue (`#5B9BD5`) for backbones and query tokens, and soft yellow (`#F4C27F`) for FPN bridge on a pure white background.

## 4. Core Visual Primitives
`query-shape-badge-strip` (distinct geometric token icons—triangle, pentagon, circle—showing pruned object queries), `video-frame-stack-crops` (3-frame perspective stacks), `dashed-memory-shortcut` (clean orthogonal dashed line linking heads back to decoder).
