# Spec `cvf25_det_11`: Adaptive Parallel RAW Image Processing & Object Detection Pipeline

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~2.58:1)
- **Domains**: `cv`, `computer-vision`, `object-detection`, `raw-vision`
- **Visual Inspiration Reference**: *Beyond RGB: Adaptive Parallel Processing for RAW Object Detection* (ICCV2025, Fig.2)

## 1. Functional Role
Two-tier architecture overview for RAW-domain object detection: a minimalist top macro ribbon (`RAW -> Packing -> RAM -> Object Detector -> Loss`) expanded below into the parallel Raw Adaptation Module (RAM) and its Processor Unit sub-block.

## 2. Layout Skeleton
Horizontal two-tier composition (24% top ribbon : 76% bottom expanded detail). Top ribbon gives the complete pipeline in 5 clean steps. Bottom row places the expanded `Raw Adaptation Module (RAM)` on the left/center (Packed RAW -> RPE -> 4 parallel Gamma/CCM/WB/Brightness processors -> Concat -> Feature Fusion) and a vertical `Processor Unit` inset + compact 4-icon architectural legend on the far right.

## 3. Color Palette & Typography
- **Primary**: `#4D908E`, `#577590`
- **Accent**: `#E76F51`, `#F4A261`
- **Neutral**: `#F4F6F8`, `#CBD5E1`, `#1E293B`
- **Styling & Typography Notes**: Calm editorial sage-mint (`#4D908E`) for parallel ISP processors and fusion tensors, muted slate (`#577590`, `#F4F6F8`) for neutral structural containers, and subtle coral-amber (`#E76F51`, `#F4A261`) for detection loss and parameter prediction arrows.

## 4. Core Visual Primitives
`top-ribbon-overview` (clean single-line macro flow above detailed sub-diagram), `parallel-processor-fan` (4 vertically stacked equal-width processing branches merging into `C`), `bottom-right-icon-legend` (clean key defining conv, pooling, FC, batch norm, concat icons).
