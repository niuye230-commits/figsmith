# Spec `cvf25_det_01`: Decoupled-Query Monocular 3D Object Detector Pipeline

- **Venue / Fit**: CVPR 2025 (double-column, aspect ~1.74:1)
- **Domains**: `cv`, `computer-vision`, `object-detection`, `monocular-3d`, `detr`
- **Visual Inspiration Reference**: *MonoDGP: Monocular 3D Object Detection with Decoupled-Query and Geometry-Error Priors* (CVPR2025, Fig.2)

## 1. Functional Role
End-to-end monocular 3D object detection overview coupling a shared 2D visual/depth encoder with decoupled 2D and 3D transformer decoders feeding parallel category, box, and geometry-error depth heads.

## 2. Layout Skeleton
Three-column left-to-right grid (25% : 45% : 30%). Far-left stacks Input RGB -> Backbone -> 4-scale horizontal feature bars -> Region Segmentation Head; center pairs Visual Encoder & Depth Encoder with two vertically stacked dashed decoder loops (2D decoder on top, 3D decoder below, annotated x3); far-right aligns 7 compact prediction heads vertically with an explicit inline geometry equation.

## 3. Color Palette & Typography
- **Primary**: `#6B8EC2`, `#D4E4F7`
- **Accent**: `#E8A87C`, `#F6D5B8`
- **Neutral**: `#FFFFFF`, `#F8FAFC`, `#334155`
- **Styling & Typography Notes**: Cool periwinkle-blue (`#6B8EC2`, `#D4E4F7`) distinguishes depth/geometry branches from warm apricot-peach (`#E8A87C`, `#F6D5B8`) for visual/2D query branches against a crisp white canvas (`#FFFFFF`) and dark charcoal arrows (`#334155`). Clean serif/sans labels with small `x3` multiplier tags beside dashed frames.

## 4. Core Visual Primitives
`real-rgb-crop` (driving scene input + binary depth masks), `feature-pyramid-bars` (four stacked tinted rectangles `f0..f3`), `dashed-decoder-stack` (thin dashed loops around Attn+FFN layers), `query-token-squares` (aligned square tokens for 2D/3D queries), `geometry-formula-callout` (clean inline equation connecting 2D size to depth).
