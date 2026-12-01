# Spec `cvf25_seg_10`: Hierarchical RGB-D Segmentation Backbone with Geometry Self-Attention Zoom-In

- **Venue / Fit**: CVPR 2025 (double-column, aspect ~2.37:1)
- **Domains**: `cv`, `computer-vision`, `segmentation`, `semantic-segmentation`, `rgbd`
- **Visual Inspiration Reference**: *DFormerv2: Geometry Self-Attention for RGBD Semantic Segmentation* (CVPR2025, Fig.4)

## 1. Functional Role
Textbook hierarchical RGB-D semantic segmentation diagram pairing `(a) Architecture of DFormerv2` across 4 resolution scales (`1/4` to `1/32`) on top with two enlarged micro-block panels underneath: `(b) Details of the RGB-D Block` and `(c) Geometry Self-Attention`.

## 2. Layout Skeleton
Horizontal two-tier architecture (50% top macro : 50% bottom split 38% `(b)` : 62% `(c)`). Top row flows left-to-right: RGB+Depth pair -> 4 dashed stage groups (`Patch Embedding/Merging + RGB-D Block`, annotated `x N1..N4` with resolution tags above) -> `Decoder Head` -> Prediction mask. Bottom-left `(b)` zooms into one residual block (`LN -> Geo Self-Attn -> + -> LN -> MLP -> +`); bottom-right `(c)` explicitly traces axial `GeoAttn^x` / `GeoAttn^y` tensor shapes (`HW x W`, `C x H x W`).

## 3. Color Palette & Typography
- **Primary**: `#E9C46A`, `#6A994E`
- **Accent**: `#BC4749`, `#5B8DBE`
- **Neutral**: `#FFFFFF`, `#F8FAFC`, `#1E293B`
- **Styling & Typography Notes**: Warm, publication-classic palette: soft butter-cream (`#FFF3CD` / `#E9C46A`) for RGB-D blocks, pale sage (`#D8F3DC` / `#6A994E`) for Patch Merging, soft lavender/sky (`#5B8DBE`) for Embedding & Decoder Head, and crisp black/charcoal orthogonal lines.

## 4. Core Visual Primitives
`four-stage-resolution-header` (aligned `h/4 x w/4 x C` .. `h/32 x w/32 x 8C` labels), `macro-to-micro-zoom-panels` (clean rounded sub-frames `(b)` and `(c)` expanding top stage), `axial-geometry-attention-flow` (explicit Q/K/V + geometry prior `G^x, G^y` matrix multiply path).
