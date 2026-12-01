# Spec `cvf25_seg_02`: Panoramic SAM 2 Adaptation with Dual-Stream Memory & Semantic Decoder

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~2.80:1)
- **Domains**: `cv`, `computer-vision`, `segmentation`, `sam`, `panoramic`
- **Visual Inspiration Reference**: *OmniSAM: Omnidirectional Segment Anything Model for UDA in Panoramic Semantic Segmentation* (ICCV2025, Fig.1)

## 1. Functional Role
Unsupervised domain adaptation framework for panoramic semantic segmentation built on SAM 2, showing parallel pinhole (source) and panoramic (target) streams linked by shared weights, LoRA adapters, prototypical adaptation, and a dedicated Semantic Mask Decoder.

## 2. Layout Skeleton
Three-column left-to-right flow (22% : 56% : 22%). Left shows `Data Preprocessing` (Pinhole vs. Panoramic overlap sequences) with a top-left `Frozen / Trainable` pill legend. Center encloses symmetric top/bottom SAM 2 streams (`Image Encoder -> Memory Attention -> Semantic Mask Decoder -> Memory Encoder`) bridged centrally by a blush-highlighted `FoV-based Prototypical Adaptation` hub and top/bottom Memory Banks. Right tinted gold panel stacks the `Semantic Mask Decoder` layers.

## 3. Color Palette & Typography
- **Primary**: `#4A8FE7`, `#F4A261`
- **Accent**: `#E07A5F`, `#E9B44C`
- **Neutral**: `#F4F6FA`, `#CBD5E1`, `#1E293B`
- **Styling & Typography Notes**: Vibrant yet balanced color encoding: sky-blue (`#4A8FE7`) for frozen SAM 2 encoders, warm orange (`#F4A261`) for trainable LoRA/attention layers, rose-pink (`#E07A5F`) for the novel central adaptation hub, and warm gold (`#E9B44C`) for the right-hand semantic decoder.

## 4. Core Visual Primitives
`symmetric-dual-stream-frame` (mirrored top/bottom pipelines with vertical `Shared Weights` links), `lora-adapter-pills` (compact orange LoRA pills pinned to encoders), `vertical-decoder-sidebar` (dedicated right-column decoder breakdown).
