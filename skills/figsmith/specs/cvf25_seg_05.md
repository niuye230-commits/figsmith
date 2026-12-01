# Spec `cvf25_seg_05`: Hierarchical Early-Layer Fusion & Fine-Grained Compensation for CLIP Segmentation

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~1.77:1)
- **Domains**: `cv`, `computer-vision`, `segmentation`, `open-vocabulary`, `clip`
- **Visual Inspiration Reference**: *CLIPer: Hierarchically Improving Spatial Representation of CLIP for Open-Vocabulary Semantic Segmentation* (ICCV2025, Fig.4)

## 1. Functional Role
Open-vocabulary semantic segmentation framework enhancing CLIP spatial fidelity via two complementary tracks: bottom `Early-layer Fusion` across transformer blocks and top `Fine-grained Compensation` leveraging Stable Diffusion (`SD`) features.

## 2. Layout Skeleton
Clean 2-tier horizontal split plus far-right output strip (82% main pipeline : 18% output masks). Bottom pale-mint zone flows right-to-left/bottom-to-top through `Block 1..N`, aggregating attention maps and CLIP text similarity (`Similarity & Fusion`). Top pale-lavender zone runs `SD -> SFSA Module` into a circular `⊗` fusion node combining both tracks to produce three stacked per-class segmentation overlays (`Chair`, `Table`, `Pottedplant`) on the right.

## 3. Color Palette & Typography
- **Primary**: `#9E86C8`, `#7FC4A6`
- **Accent**: `#F3B787`, `#E695B8`
- **Neutral**: `#FFFFFF`, `#F8FAFC`, `#334155`
- **Styling & Typography Notes**: Exceptionally harmonious pastel triad: soft lavender (`#9E86C8`) for top fine-grained compensation, sage-mint (`#7FC4A6`) for transformer blocks, warm peach (`#F3B787`) for projection/LayerNorm modules, and rose (`#E695B8`) for similarity fusion.

## 4. Core Visual Primitives
`two-tier-tinted-zones` (framed lavender top band vs. mint bottom band with italic labels), `attention-map-stack` (overlapping pastel square feature heatmaps), `per-class-mask-column` (3 vertically aligned class-specific segmentation overlays).
