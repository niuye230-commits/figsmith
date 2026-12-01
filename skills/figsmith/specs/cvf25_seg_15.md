# Spec `cvf25_seg_15`: Conformal-Calibrated Foundational Segmentation Framework (Top Overview + Bottom Zoom)

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~1.76:1)
- **Domains**: `cv`, `computer-vision`, `segmentation`, `sam`, `semi-supervised`
- **Visual Inspiration Reference**: *ConformalSAM: Unlocking the Potential of Foundational Segmentation Models in Semi-Supervised Semantic Segmentation with Conformal Prediction* (ICCV2025, Fig.2)

## 1. Functional Role
Semi-supervised foundational segmentation framework (`ConformalSAM`) contrasting a clean top semi-supervised teacher/student training loop against a detailed bottom `Calibrated Inference` panel visualizing conformal probability maps, quantile thresholds, and pseudo-label generation.

## 2. Layout Skeleton
Two-tier vertical split (38% top training overview : 62% bottom `Calibrated Inference` zoom frame with bold royal-blue title pill). Top-right hosts a super clean 5-item legend (3 arrow colors + `Frozen Model` / `Trained Model` padlock icons). Bottom rounded blue frame flows left-to-right from `SEEM / SAM` promptable decoder -> `Probability Maps` -> `Inverse Probability Maps` + `compute quantiles` -> `Conformal Predicted Masks` -> `Pseudo Label`.

## 3. Color Palette & Typography
- **Primary**: `#1D4ED8`, `#60A5FA`
- **Accent**: `#DC2626`, `#F59E0B`
- **Neutral**: `#F8FAFC`, `#CBD5E1`, `#1E293B`
- **Styling & Typography Notes**: High-contrast academic clarity: crisp royal-blue (`#1D4ED8`, `#60A5FA`) for encoders, headers, and conformal inference borders; warm amber/orange (`#F59E0B`) for probability-map curves; and sharp red (`#DC2626`) for conformal calibration paths on pure white.

## 4. Core Visual Primitives
`macro-ribbon-plus-zoom-box` (bold blue pill tab linking top module into bottom expanded frame), `3d-encoder-decoder-trapezoids` (isometric blue encoder/decoder wedges with lock icon), `probability-quantile-curves` (inline distribution & nc-curve visuals beside mask thumbnails).
