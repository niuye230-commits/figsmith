# Spec `cvf25_det_12`: Point-Supervised Oriented Object Detector with Spatial Layout Losses

- **Venue / Fit**: CVPR 2025 (double-column, aspect ~2.83:1)
- **Domains**: `cv`, `computer-vision`, `object-detection`, `oriented-detection`, `remote-sensing`
- **Visual Inspiration Reference**: *Point2RBox-v2: Rethinking Point-supervised Oriented Object Detection with Spatial Layout Among Instances* (CVPR2025, Fig.3)

## 1. Functional Role
Point-supervised oriented object detection framework for remote sensing, combining dual-view consistency learning (`Original view I` vs. `Augmented view I_aug`) with Gaussian overlap, Voronoi watershed, and edge layout losses.

## 2. Layout Skeleton
Balanced 3-zone horizontal layout framed with a vertical right-edge consistency bar. Left stacks two rotated aerial input images; center contains `Backbone + FPN` feeding a highlighted rose/mint box (`Learn from layout among instances`: Gaussian overlap & Voronoi tessellation insets beside 3 stacked loss equations `L_O`, `L_W`, `L_E`); right shows dual heatmap predictions linked by a vertical periwinkle `Symmetry-aware learning` bar, with a thin green `Copy-paste augmentation` strip below.

## 3. Color Palette & Typography
- **Primary**: `#6B7FD7`, `#52B788`
- **Accent**: `#D96B7C`, `#E9C46A`
- **Neutral**: `#F8FAFC`, `#CBD5E1`, `#1E293B`
- **Styling & Typography Notes**: Sophisticated muted pastels: dusty rose (`#D96B7C`) for layout-learning header, fresh mint (`#52B788`) for Voronoi/edge losses and augmentation strip, soft periwinkle (`#6B7FD7`) for symmetry consistency bar, and crisp white card interiors.

## 4. Core Visual Primitives
`dual-view-aerial-crops` (paired original and rotated/flipped input thumbnails), `voronoi-gaussian-diagram` (mini vector illustrations of rotated ellipses and Voronoi cells), `vertical-rotated-label-bar` (full-height right-edge pill summarizing cross-branch loss).
