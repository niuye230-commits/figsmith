# Spec `cvf25_seg_06`: Four-Stage Semantic & Sequential Alignment for Referring Video Segmentation

- **Venue / Fit**: CVPR 2025 (double-column, aspect ~2.65:1)
- **Domains**: `cv`, `computer-vision`, `segmentation`, `video`, `referring-segmentation`, `clip`
- **Visual Inspiration Reference**: *Semantic and Sequential Alignment for Referring Video Object Segmentation* (CVPR2025, Fig.3)

## 1. Functional Role
Four-stage Referring Video Object Segmentation pipeline organizing visual-text encoding, instance query generation, temporal trajectory alignment, and final mask decoding into four crystal-clear vertical bands.

## 2. Layout Skeleton
Strict 4-column left-to-right progression (`Semantic Feature Alignment` -> `Instance Query Generation` -> `Sequential Object Alignment` -> `Video Query Decoding`) with bottom stage labels and a compact top-right legend (`Object Query`, `Frozen`, `Trainable`, `Multiplication`). Each column occupies a soft distinct vertical tint with crisp orthogonal arrows passing tensor dimensions (`T x C`, `T x N x C`) across boundaries.

## 3. Color Palette & Typography
- **Primary**: `#82B366`, `#6C8EBF`
- **Accent**: `#D79B00`, `#9673A6`
- **Neutral**: `#F8FAFC`, `#E2E8F0`, `#1E293B`
- **Styling & Typography Notes**: Four harmonious pastel column washes: pale sage (`#82B366`), warm ivory-amber (`#D79B00`), soft ice-blue (`#6C8EBF`), and pale lavender (`#9673A6`), ensuring immediate stage parsing without heavy box borders.

## 4. Core Visual Primitives
`four-stage-tinted-columns` (soft borderless shaded stage bands with centered bottom captions), `temporal-trajectory-frames` (angled multi-frame query trajectories `Q^{t-1}, Q^t, Q^{t+1}`), `vertical-rotated-decoder-bars` (narrow vertical decoder blocks keeping aspect ratio compact).
