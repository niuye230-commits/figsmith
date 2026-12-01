# Spec `cvf25_det_13`: Two-Stage Cross-View 4D Radar-Camera 3D Detector (Stage 1 BEV + Stage 2 Fusion)

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~3.32:1)
- **Domains**: `cv`, `computer-vision`, `object-detection`, `3d-vision`, `radar-camera`, `bev`
- **Visual Inspiration Reference**: *CVFusion: Cross-View Fusion of 4D Radar and Camera for 3D Object Detection* (ICCV2025, Fig.2)

## 1. Functional Role
Ultra-clean two-stage 4D radar + camera 3D detection pipeline transitioning from Stage 1 Cross-Modal BEV proposal generation (left mint panel) to Stage 2 parallel Point-Guided and Grid-Guided Fusion refinement (right lilac panel).

## 2. Layout Skeleton
Wide horizontal two-stage flow (52% Stage 1 : 48% Stage 2) inside two distinct pastel rounded backdrops (`Stage 1` pale mint-green, `Stage 2` pale lavender). Stage 1 merges top `4D Radar Branch` and bottom `Camera Branch` into `RGIter-BEV Fusion -> RPN`. Stage 2 splits proposals into upper `Point-Guided Fusion (PGF)` and lower `Grid-Guided Fusion (GGF)` converging into `Self-Attention -> Refine Head`, anchored by a crisp 2-line abbreviation legend at bottom-left.

## 3. Color Palette & Typography
- **Primary**: `#5B9BD5`, `#6BBF8E`
- **Accent**: `#A78BFA`, `#F59E0B`
- **Neutral**: `#F8FAFC`, `#CBD5E1`, `#1E293B`
- **Styling & Typography Notes**: Airy ultra-low-saturation stage washes (mint `#E8F8F0` / `#6BBF8E` for Stage 1, lilac `#F3EEFA` / `#A78BFA` for Stage 2), paired with sky-blue (`#5B9BD5`) radar modules and warm amber (`#F59E0B`) camera/attention accents.

## 4. Core Visual Primitives
`two-stage-shaded-zones` (side-by-side translucent stage containers with italic corner labels), `dual-guided-fusion-tracks` (parallel top/bottom refinement branches), `inline-abbreviation-footer` (compact glossary bar defining `VT`, `GPE`, `CMDA` and operator symbols).
