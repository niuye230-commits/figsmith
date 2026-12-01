# Spec `cvf25_seg_12`: Space-Time Perceptive Clues & Temporal Affinity for Satellite Segmentation

- **Venue / Fit**: CVPR 2025 (double-column, aspect ~1.87:1)
- **Domains**: `cv`, `computer-vision`, `segmentation`, `remote-sensing`, `weakly-supervised`, `video`
- **Visual Inspiration Reference**: *Exact: Exploring Space-Time Perceptive Clues for Weakly Supervised Satellite Image Time Series Semantic Segmentation* (CVPR2025, Fig.2)

## 1. Functional Role
Rich three-panel weakly supervised satellite time-series segmentation diagram: `(a) Training Pipeline` on top connecting Temporal and Spatial Encoders, expanded below into `(b) Explore Spatial Perceptive Clues` (left) and `(c) Temporal-Aware Affinity Propagation` (right).

## 2. Layout Skeleton
Two-row composition (54% top full-width `(a)` : 46% bottom split 48% `(b)` : 52% `(c)`). Top row flows left-to-right from `Satellite Image Time Series` -> `Embed to tokens` -> dashed `Temporal Encoder` -> central `Spatial Clues / Temporal Affinity` -> dashed `Spatial Encoder` -> `Classification`. Bottom-left `(b)` sits in a pale peach-rose card showing raw CAM clustering & prototype update; bottom-right `(c)` sits in a pale mint card detailing temporal-to-class attention weighting and affinity matrix propagation.

## 3. Color Palette & Typography
- **Primary**: `#E07A8C`, `#52B788`
- **Accent**: `#7B68EE`, `#F4A261`
- **Neutral**: `#FFFFFF`, `#F8FAFC`, `#1E293B`
- **Styling & Typography Notes**: Distinctive soft pastel storytelling: rose-coral (`#E07A8C`) for temporal/spatial transformer streams and Panel (b) backdrop, fresh mint (`#52B788`) for token/affinity modules and Panel (c) backdrop, and slate-indigo (`#7B68EE`) for cross-stage connectors.

## 4. Core Visual Primitives
`satellite-time-series-stack` (3 stacked multi-temporal remote-sensing maps), `cluster-scatter-update-diagram` (compact 2D scatter with cluster centroids & arrows), `affinity-matrix-propagation` (explicit numeric attention table + stacked 3D affinity cubes).
