# Spec `cvf25_det_09`: Open-Vocabulary Multi-View Indoor 3D Detector (Training vs. Inference Split)

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~2.61:1)
- **Domains**: `cv`, `computer-vision`, `object-detection`, `open-vocabulary`, `3d-vision`
- **Visual Inspiration Reference**: *OpenM3D: Open Vocabulary Multi-view Indoor 3D Object Detection without Human Annotations* (ICCV2025, Fig.2)

## 1. Functional Role
Open-vocabulary multi-view indoor 3D object detection pipeline contrasting offline Voxel-Semantic Feature Alignment (left) against zero-shot Open-Vocabulary Classification at inference (right).

## 2. Layout Skeleton
Clean 68% : 32% side-by-side layout separated by a thin gap. Left panel (`Voxel-Semantic Feature Alignment (training)`) runs two parallel horizontal tracks: upper track extracts 2D Segments -> CLIP Image Enc -> 2D CLIP Features; lower track lifts Multi-view RGB Frames -> 3D Voxel Volume -> M3DConv -> Voxel Feature, linked vertically by a bidirectional `alignment` arrow. Right panel (`OV Classification (inference)`) matches Voxel Features against CLIP Text embeddings of arbitrary class prompts to output 3D indoor bounding boxes.

## 3. Color Palette & Typography
- **Primary**: `#5B9BD5`, `#4CAF50`
- **Accent**: `#F59E0B`, `#E07A5F`
- **Neutral**: `#F8FAFC`, `#CBD5E1`, `#334155`
- **Styling & Typography Notes**: Cool steel-blue (`#5B9BD5`) frames the inference/text panel and 3D voxel geometry; fresh emerald (`#4CAF50`) highlights aligned voxel/CLIP feature tokens; warm amber/coral (`#F59E0B`, `#E07A5F`) emphasizes 2D segment masks and visual prompts.

## 4. Core Visual Primitives
`split-train-infer-panels` (distinct tinted headers for training vs. inference), `3d-voxel-cube-volume` (translucent 3D grid cube with highlighted active voxel), `clip-dual-encoder-alignment` (matched color-coded token grids linked by alignment/matching arrows).
