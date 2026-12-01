# Spec `cvf25_det_10`: Test-Time Dual Uncertainty Optimization for Monocular 3D Detection

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~3.05:1)
- **Domains**: `cv`, `computer-vision`, `object-detection`, `monocular-3d`
- **Visual Inspiration Reference**: *Adaptive Dual Uncertainty Optimization: Boosting Monocular 3D Object Detection under Test-Time Shifts* (ICCV2025, Fig.3)

## 1. Functional Role
Test-time adaptation overview for monocular 3D detection combining a left meta-framework with two explicit right-hand optimization modules: Conjugate Optimization (top-right) and Normal Field Constraint (bottom-right).

## 2. Layout Skeleton
Compact 3-panel puzzle layout (36% left full-height `(a) Meta Framework` : 64% right split horizontally into top `(b) Conjugate Optimization` and bottom `(c) Normal Field Constraint`). Panel (a) shows Test Image -> Backbone -> Multi-branch heads (`Heatmap`, `Location`, `Size`, `Multi-head Depth`). Panels (b) and (c) embed mini analytical graphics (entropy curve, score bar arrows, distorted vs. consistent surface normal maps) right inside the architecture flow.

## 3. Color Palette & Typography
- **Primary**: `#1E6091`, `#2A9D8F`
- **Accent**: `#F59E0B`, `#D95D39`
- **Neutral**: `#F8FAFC`, `#E2E8F0`, `#1E293B`
- **Styling & Typography Notes**: Deep ocean-blue (`#1E6091`) and teal (`#2A9D8F`) anchor structural borders and depth modules, paired with golden amber (`#F59E0B`) framing Panel (b) and warm coral (`#D95D39`) highlighting loss arrows and hard-sample annotations.

## 4. Core Visual Primitives
`three-bordered-subpanels` (rounded color-coded frames `(a)`, `(b)`, `(c)` fitting tightly with zero wasted area), `inline-mini-distribution-plot` (compact schematic bell/entropy curves), `surface-normal-map-comparison` (side-by-side before/after normal map tiles).
