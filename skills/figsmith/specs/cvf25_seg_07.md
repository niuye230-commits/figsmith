# Spec `cvf25_seg_07`: Two-Tier CLIP Patch Correlation Reconstruction for Open-Vocab Segmentation

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~2.05:1)
- **Domains**: `cv`, `computer-vision`, `segmentation`, `open-vocabulary`, `clip`
- **Visual Inspiration Reference**: *CorrCLIP: Reconstructing Patch Correlations in CLIP for Open-Vocabulary Semantic Segmentation* (ICCV2025, Fig.3)

## 1. Functional Role
Training-free open-vocabulary semantic segmentation diagram pairing a top `Overall Pipeline` (CLIP text/visual encoders -> Feature Refinement -> Map Correction) with two bottom zoom-in panels explaining `Scope Reconstruction` (left) and `Value Reconstruction` (right).

## 2. Layout Skeleton
Two-row dashed-container layout (48% top full-width : 52% bottom split 52% : 48%). Top dashed blue panel flows cleanly left-to-right from image + class names to segmentation map. Bottom-left dashed teal panel (`Scope Reconstruction`) shows Mask Generator -> merged region masks -> Masked Softmax; bottom-right dashed blue panel (`Value Reconstruction`) merges similarity matrix and token embeddings into refined values.

## 3. Color Palette & Typography
- **Primary**: `#2D7891`, `#3B82F6`
- **Accent**: `#E07A5F`, `#F2B84B`
- **Neutral**: `#FFFFFF`, `#F8FAFC`, `#1E293B`
- **Styling & Typography Notes**: Clean cool-warm contrast: steel-teal (`#2D7891`) and royal blue (`#3B82F6`) dashed panel outlines with warm coral (`#E07A5F`) and golden amber (`#F2B84B`) highlights on core operator blocks (`Textual Encoder`, `Visual Encoder`, `Masked Softmax`).

## 4. Core Visual Primitives
`three-dashed-rounded-panels` (clean thin dashed borders separating macro pipeline from two micro mechanisms), `similarity-heatmap-matrices` (embedded viridis correlation maps), `region-mask-overlay-crops` (vivid blue/green superpixel mask overlays).
