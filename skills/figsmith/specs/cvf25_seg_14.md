# Spec `cvf25_seg_14`: Frequency Feature Rectification & False Token Selection for Weakly Supervised Segmentation

- **Venue / Fit**: CVPR 2025 (double-column, aspect ~1.74:1)
- **Domains**: `cv`, `computer-vision`, `segmentation`, `semantic-segmentation`, `weakly-supervised`, `frequency`
- **Visual Inspiration Reference**: *FFR: Frequency Feature Rectification for Weakly Supervised Semantic Segmentation* (CVPR2025, Fig.2)

## 1. Functional Role
Weakly supervised semantic segmentation overview (`FFR`) pairing a left/center ViT encoder + Dual Segmentation Heads pipeline with two right-hand analytical zoom boxes for `Frequency Features Masking (FFM)` and `False Segmentation Tokens Selection (FSTS)`.

## 2. Layout Skeleton
Asymmetric 64% : 36% layout. Left/center flows bottom-to-top and left-to-right inside a pale cream container: `ViT Encoder -> Ori Feature -> FSTS -> FFM -> Dilated Convolution -> Dual Segmentation Heads`, with crisp crimson loss arrows (`L_cls`, `L_r`, `L_s1`, `L_s2`). Right column stacks a compact top `FFM` frequency-masking box (Ori -> Spectrogram -> Low/High) above a warm-tinted `FSTS` token rectification visual.

## 3. Color Palette & Typography
- **Primary**: `#E5989B`, `#81C784`
- **Accent**: `#7E57C2`, `#D95D39`
- **Neutral**: `#F8FAFC`, `#CBD5E1`, `#1E293B`
- **Styling & Typography Notes**: Warm editorial contrast: pale lavender/cream structural fills (`#F3EEFA`, `#FDF6EC`), soft coral-rose (`#E5989B`) for FSTS/loss framing, muted mint (`#81C784`) for token rectification, and sharp crimson (`#D95D39`) reserved strictly for loss terms and supervision arrows.

## 4. Core Visual Primitives
`frequency-spectrogram-crops` (embedded 2D FFT spectrogram & low/high-pass feature visuals), `cam-heatmap-comparisons` (side-by-side CAM heatmaps proving false-token suppression), `dual-zoom-callout-panels` (two stacked right-hand mechanism boxes).
