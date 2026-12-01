# Spec `cvf25_det_14`: Continual Domain-Adaptive Detector with Diffusion Parameter Generator & LoRA

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~2.21:1)
- **Domains**: `cv`, `computer-vision`, `object-detection`, `diffusion`
- **Visual Inspiration Reference**: *Continual Adaptation: Environment-Conditional Parameter Generation for Object Detection in Dynamic Scenarios* (ICCV2025, Fig.2)

## 1. Functional Role
Continual test-time adaptation architecture for object detection integrating a top frozen detector trunk (`Encoder -> N Backbone Blocks -> RPN -> RoI Pooling`) with three specialized adaptation modules underneath: Conditional Parameter Generator, Domain-aware LoRA Adapter, and Class-Centered Optimal Transport Alignment.

## 2. Layout Skeleton
Two-row horizontal composition (45% top detector trunk : 55% bottom 3 adaptation cards). Top row flows straight left-to-right; bottom row aligns three equal-height rounded cards underneath (`Conditional Parameter Generator` with Diffusion Model, `Domain-aware Adapter` with paired LoRA matrices, `Class-Centered OT Alignment` with visual Cost/Transport matrices), anchored by a clean bottom-left legend box.

## 3. Color Palette & Typography
- **Primary**: `#6A95C7`, `#D9E8F6`
- **Accent**: `#E59866`, `#FDEBD0`
- **Neutral**: `#F8FAFC`, `#CBD5E1`, `#1E293B`
- **Styling & Typography Notes**: Cool steel-blue (`#6A95C7`, `#D9E8F6`) designates frozen backbone & diffusion blocks, while warm cream-amber (`#E59866`, `#FDEBD0`) highlights trainable LoRA adapters and OT alignment matrices on crisp white backgrounds.

## 4. Core Visual Primitives
`lora-low-rank-triangles` (paired trapezoidal/triangular `A`/`B` low-rank adaptation blocks), `ot-transport-matrix-grid` (compact color-coded Cost Matrix and Transport Matrix grids), `frozen-trainable-legend-box` (left-aligned symbol/acronym glossary).
