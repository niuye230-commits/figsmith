# Spec `cvf25_seg_01`: SAM 2 Video Referring Segmentation with Global-Historical Aggregator

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~2.14:1)
- **Domains**: `cv`, `computer-vision`, `segmentation`, `sam`, `video`, `referring-segmentation`
- **Visual Inspiration Reference**: *MPG-SAM 2: Adapting SAM 2 with Mask Priors and Global Context for Referring Video Object Segmentation* (ICCV2025, Fig.2)

## 1. Functional Role
Comprehensive SAM 2 adaptation pipeline for Referring Video Object Segmentation, fusing multi-frame video features and text prompts through a top `Hierarchical Global-Historical Aggregator` and a bottom `Mask Prior Generator` into SAM 2's prompt/memory decoders.

## 2. Layout Skeleton
Left-to-right 3-stage layout (18% : 62% : 20%). Left column stacks Video Frame input -> `SAM 2 Image Encoder` on top and Text Prompt -> `Multimodal Encoder` below. Center splits into two crisp enclosing boxes: top `Hierarchical Global-Historical Aggregator` (Pixel-level & Object-level Fusion) and bottom `Mask Prior Generator` (vertical Spatiotemporal Attn/MLP blocks). Right column links `SAM 2 Prompt Encoder`, `Memory Encoder`, `Mask-text Similarity Loss`, and output video mask stack, with a tiny `Reshape / Freeze` legend at top-right.

## 3. Color Palette & Typography
- **Primary**: `#5B9BD5`, `#9B89C8`
- **Accent**: `#F2B84B`, `#E07A5F`
- **Neutral**: `#FFFFFF`, `#F8FAFC`, `#1E293B`
- **Styling & Typography Notes**: Soft ice-blue (`#5B9BD5`) for SAM 2 image/memory encoders, warm butter-yellow (`#F2B84B`) for multimodal/attention modules, gentle lilac (`#9B89C8`) for prompt/mask fusion, and peach-coral (`#E07A5F`) for key aggregation modules.

## 4. Core Visual Primitives
`video-frame-stack-crops` (offset stacked video frames with highlighted target mask), `vertical-rotated-module-pills` (compact 90-degree blocks saving horizontal width in dense flows), `nested-dashed-submodules` (clean inner framing of Aggregator and Prior Generator).
