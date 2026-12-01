# Spec `cvf_seg_002`: Multi-Scale Encoder-Decoder Segmentation Architecture

- **Venue / Fit**: CVPR / ICCV double-column (`1600 x 780`, aspect ~2.05:1)
- **Domains**: `computer-vision`, `semantic-segmentation`, `instance-segmentation`

## 1. Functional Role
Architecture overview (`pipeline_overview`, `module_architecture`) for dense
prediction / segmentation models featuring hierarchical downsampling, cross-scale
skip fusion, and pixel/mask decoding.

## 2. Layout Skeleton
- **Primary Flow**: Symmetric U-shape or stepped left-to-right hourglass:
  Input RGB (left) -> descending 4-scale Encoder blocks -> central bottleneck
  / novel context module -> ascending Decoder blocks -> Mask Overlay (right).
- **Skip Connections**: Horizontal bridge arrows connecting matching resolutions
  (`1/4`, `1/8`, `1/16`) across the top/center, passing through compact circular
  fusion badges (`⊕` or `Fuse`).
- **Optional Zoom Inset**: Bottom-right callout box detailing the proposed
  decoder block if it contains non-trivial attention/gating.

## 3. Color Palette & Typography
- **Primary**: `#2C3E7B` (encoder stages), `#3B8B6E` (decoder stages)
- **Accent (Proposed Novelty)**: `#E07A2B` stroke + `#FEF5EC` fill on the
  cross-scale fusion bridge / mask refinement module.
- **Neutral**: `#F4F6FA` background bands, `#CBD5E1` subtle grid guides, `#1E293B` text.
- **Typography**: `Arial` (`Bold` 18–20px headers, `Regular` 16px resolution tags
  like `H/4 x W/4 x C1` aligned cleanly under each feature block).

## 4. Core Visual Primitives
- `real-rgb-crop`: Input RGB image and color-coded segmentation mask prediction
- `3d-tensor-stack`: Progressive height-scaled slabs visualizing spatial resolution drop
- `skip-bridge-arrows`: Parallel horizontal orthogonal connectors with fusion badges
- `operator-badge`: Circular `18px` badges for `⊕`, `⊗`, `Up`, `Concat`
- `scale-ruler`: Clean resolution labels aligned on a single horizontal baseline
