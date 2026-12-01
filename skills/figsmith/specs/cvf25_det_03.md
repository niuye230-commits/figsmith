# Spec `cvf25_det_03`: Query-Based Radar-Camera 3D BEV Detector with Polar Ray Sampling

- **Venue / Fit**: CVPR 2025 (double-column, aspect ~2.19:1)
- **Domains**: `cv`, `computer-vision`, `object-detection`, `3d-vision`, `radar-camera`, `bev`
- **Visual Inspiration Reference**: *RaCFormer: Towards High-Quality 3D Object Detection via Query-based Radar-Camera Fusion* (CVPR2025, Fig.2)

## 1. Functional Role
Multi-sensor 3D object detection overview fusing sparse radar point clouds and multi-view camera images into BEV representations refined by circular queries and polar ray sampling.

## 2. Layout Skeleton
Two-branch converging left-to-right layout inside a soft neutral outer border: top-left processes Radar points -> Pillar Encoder -> Radar BEV; bottom-left processes Multi-camera RGB -> Image Encoder -> Lift-Splat-Shoot -> Camera BEV. Right half splits vertically: top shows a circular polar query diagram with a zoomed `Ray Sampling` callout box; bottom houses the stacked `Transformer Decoder (xL)` ending in `CLS Head` and `REG Head`.

## 3. Color Palette & Typography
- **Primary**: `#60A5FA`, `#A78BFA`
- **Accent**: `#F59E0B`, `#34D399`
- **Neutral**: `#F8FAFC`, `#CBD5E1`, `#1E293B`
- **Styling & Typography Notes**: Restrained low-saturation pastels: soft sky-blue (`#60A5FA`) and blush-pink/lilac (`#A78BFA`) for radar/attention modules, warm amber (`#F59E0B`) for depth/camera BEV, and sage green (`#34D399`) for BEV ray-sampling blocks on pure white (`#F8FAFC`).

## 4. Core Visual Primitives
`polar-circular-grid` (concentric circles + radial spokes representing circular queries), `ray-sampling-zoom-callout` (dashed inset detailing sample points along a ray), `dual-sensor-input-stack` (stacked radar depth + multi-view camera thumbnails), `3d-bev-slab-icons` (isometric BEV tiles), `stacked-decoder-cards` (4 clean horizontal layers).
