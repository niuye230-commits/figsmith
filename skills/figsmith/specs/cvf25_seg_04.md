# Spec `cvf25_seg_04`: Three-Stage Instance Replay Pipeline for Continual Semantic Segmentation

- **Venue / Fit**: CVPR 2025 (double-column, aspect ~3.37:1)
- **Domains**: `cv`, `computer-vision`, `segmentation`, `semantic-segmentation`
- **Visual Inspiration Reference**: *Beyond Background Shift: Rethinking Instance Replay in Continual Semantic Segmentation* (CVPR2025, Fig.4)

## 1. Functional Role
Panoramic three-stage continual semantic segmentation framework illustrating how stored old-class object cutouts (`Instance Storage`) are selected and pasted onto new scenes (`Class Combination`) for knowledge-distilled `Enhanced Training`.

## 2. Layout Skeleton
Strict three-column triptych (22% : 42% : 36%) with distinct pastel stage backdrops: left ice-blue (`Instance Storage`: Old Data -> Instance Pool of isolated cutouts), center warm peach (`Class Combination`: New Image + old model -> Instance Selection -> Instance Placement), right mint-green (`Enhanced Training`: previous vs. current segmentation networks supervised by `L_rskd` and `L_mbce` against ground truth + pasted masks).

## 3. Color Palette & Typography
- **Primary**: `#6FA8DC`, `#93C47D`
- **Accent**: `#F6B26B`, `#E06666`
- **Neutral**: `#F8FAFC`, `#CBD5E1`, `#1E293B`
- **Styling & Typography Notes**: Clear stage-separated pastel washes: powder blue (`#6FA8DC` / `#EDF5FC`) for Stage 1, warm apricot (`#F6B26B` / `#FFF5EB`) for Stage 2, and fresh mint (`#93C47D` / `#EEF8EE`) for Stage 3, keeping dense image thumbnails visually organized.

## 4. Core Visual Primitives
`three-tinted-stage-panels` (three rounded stage cards with bold centered top titles), `instance-cutout-pool` (isolated object sprites grouped inside a rounded memory box), `dual-network-distillation-pair` (paired encoder-decoder hourglass icons labeled `f^{t-1}` and `f^t`).
