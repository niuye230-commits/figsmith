# Spec `cvf25_det_02`: Three-Tier Teacher-TA-Student Knowledge Distillation Detector

- **Venue / Fit**: CVPR 2025 (double-column, aspect ~1.67:1)
- **Domains**: `cv`, `computer-vision`, `object-detection`, `3d-vision`, `knowledge-distillation`, `bev`
- **Visual Inspiration Reference**: *MonoTAKD: Teaching Assistant Knowledge Distillation for Monocular 3D Object Detection* (CVPR2025, Fig.2)

## 1. Functional Role
Cross-modal knowledge distillation pipeline transferring 3D geometric cues from a LiDAR Teacher through a Camera Teaching Assistant (TA) down to a lightweight Camera Student detector.

## 2. Layout Skeleton
Asymmetric 72% : 28% split. Left section stacks three equal-height dashed horizontal tracks top-to-bottom (`LiDAR Teacher` -> `Camera TA` -> `Camera Student`) with identical left-to-right rhythm (Input -> Backbone -> BEV Feature -> BEV Detector). Right sidebar pairs a top dashed `Distillation Relation` box with a crisp vertical symbol legend underneath.

## 3. Color Palette & Typography
- **Primary**: `#C85AA3`, `#F47C98`
- **Accent**: `#F59E0B`, `#E11D48`
- **Neutral**: `#FFFFFF`, `#F8FAFC`, `#1E293B`
- **Styling & Typography Notes**: Each tier owns a single unmistakable hue family: orchid-magenta (`#C85AA3`) for LiDAR Teacher, rose-coral (`#F47C98`) for Camera TA, and warm amber-orange (`#F59E0B`) for Camera Student, with dashed pink/purple distillation arrows separating supervision signals.

## 4. Core Visual Primitives
`three-tier-dashed-bands` (rounded dashed containers stacked vertically), `3d-tensor-slabs` (color-coded feature block progressions), `isometric-bev-rhombus` (tilted parallelogram BEV maps), `distillation-relation-sidebar` (vertical feature comparison tree), `operator-legend-column` (dotted lines + circular outer-product and subtraction symbols).
