# Spec `cvf25_seg_13`: Three-Panel Auto-Prompt SAM Architecture for Volumetric Medical Segmentation

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~2.70:1)
- **Domains**: `cv`, `computer-vision`, `segmentation`, `sam`, `medical`, `3d-vision`
- **Visual Inspiration Reference**: *MaskSAM: Auto-prompt SAM with Mask Classification for Volumetric Medical Image Segmentation* (ICCV2025, Fig.3)

## 1. Functional Role
Clean three-panel modular architecture for 3D volumetric medical SAM (`MaskSAM`), neatly separating `(a) Redesigned Image Encoder` (with DConvAdapters), `(b) Prompt Generator` (auxiliary masks/boxes/class tokens), and `(c) Redesigned Mask Decoder`.

## 2. Layout Skeleton
Balanced 3-column horizontal composition (30% `(a)` : 35% `(b)` : 35% `(c)`), each framed in a clean white/subtle card with centered bottom captions. Panel (a) flows bottom-to-top from 3D CT/MRI slices through repeated `Attention + DConvAdapter (x3)` blocks; Panel (b) runs a multi-scale encoder-decoder ladder predicting binary masks, boxes, and classifier tokens; Panel (c) flows bottom-to-top through Self-Attention, DMLPadapters, and Cross-Attention layers.

## 3. Color Palette & Typography
- **Primary**: `#F4A261`, `#81C784`
- **Accent**: `#64B5F6`, `#A78BFA`
- **Neutral**: `#FFFFFF`, `#F8FAFC`, `#334155`
- **Styling & Typography Notes**: Soft clinical pastel palette: warm apricot-peach (`#F4A261` / `#FEE5CB`) for novel DConv/DMLP adapters, pale sage-mint (`#81C784`) for conv/prompt generator ladders, and pale sky-blue (`#64B5F6`) for attention and image-encoder blocks.

## 4. Core Visual Primitives
`three-vertical-module-panels` (three balanced side-by-side architectural breakdowns), `3d-medical-slice-stack` (stacked grayscale volumetric CT/MRI slices), `multi-scale-decoder-skip-ladder` (stepped encoder-decoder skip connections with dimension tags).
