# Spec `cvf25_det_08`: Single-Domain Open-Set Detector with Embedding Graph Compaction

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~3.45:1)
- **Domains**: `cv`, `computer-vision`, `object-detection`, `open-world`, `detr`
- **Visual Inspiration Reference**: *ASGS: Single-Domain Generalizable Open-Set Object Detection via Adaptive Subgraph Searching* (ICCV2025, Fig.2)

## 1. Functional Role
Panoramic open-set object detection diagram connecting a standard DETR encoder-decoder on the left to explicit embedding-space cluster compaction and adaptive unknown-object subgraph searching on the right.

## 2. Layout Skeleton
Wide 3-section horizontal narrative (28% : 30% : 42%). Left shows RGB -> Backbone -> Transformer Encoder-Decoder outputting color-coded matched/unmatched query tokens. Center visualizes 2D latent clusters (soft circular clouds) with matched vs. unmatched queries. Right dashed panel splits into top `Subgraph-wise Unknown Learning (L_SUL)` and bottom `Class-wise Embedding Compaction (L_CEC)` with an explicit Pull/Push arrow legend.

## 3. Color Palette & Typography
- **Primary**: `#60A5FA`, `#34D399`
- **Accent**: `#F59E0B`, `#E11D48`
- **Neutral**: `#FFFFFF`, `#E2E8F0`, `#1E293B`
- **Styling & Typography Notes**: High-legibility cluster hues (sky-blue `#60A5FA`, mint-green `#34D399`, warm amber `#F59E0B`) rendered as translucent pastel clouds (`opacity ~0.25`) behind crisp solid geometric markers (squares, stars, circles) on pure white.

## 4. Core Visual Primitives
`embedding-cluster-canvas` (soft circular class regions with scatter points), `pull-push-subgraph-diagram` (solid attraction vs. dashed repulsion vectors), `matched-vs-unmatched-tokens` (color-coded square token strip bridging detector to latent space).
