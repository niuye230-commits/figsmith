# Spec `cvf_cmp_006`: Qualitative Comparison Grid with ROI Zoom Callouts

- **Venue / Fit**: CVPR / ICCV double-column (`1600 x 840`, aspect ~1.90:1)
- **Domains**: `computer-vision`, `restoration`, `segmentation`, `detection`

## 1. Functional Role
Qualitative visual comparison (`comparison_grid`, `ablation_visual`) placing
Ground Truth, baselines, and **Ours** side-by-side with synchronized enlarged
Region-of-Interest (ROI) crops that prove visual superiority.

## 2. Layout Skeleton
- **Grid Structure**: Clean `R x C` matrix (typically 2–3 rows of test scenes x
  4–5 method columns: `Input`, `Baseline A`, `Baseline B`, `Ours`, `GT`).
- **ROI Callout Layout**: Either (a) full image on top with 2 side-by-side
  enlarged ROI patches tucked directly underneath each column, OR (b) full scene
  on far left with 2 colored ROI boxes (`#DC2626` red, `#D97706` amber) and
  method columns showing matching enlarged crops on the right.
- **Alignment**: Strict zero-jitter column alignment (`4–8px` inter-column gap),
  method names centered in a clean header bar, **Ours** bolded with subtle top
  accent underline.

## 3. Color Palette & Typography
- **Primary**: `#0F172A` crisp labels, `#FFFFFF` pure white canvas background
- **Accent**: `#DC2626` (ROI Box 1), `#D97706` (ROI Box 2), `#2563EB` subtle
  underline/highlight on the **Ours** column header.
- **Neutral**: `#E2E8F0` hairline 1px image frames, `#475569` secondary PSNR/mIoU tags.
- **Typography**: `Arial` (`Bold` 18px column headers, `Regular` 16px metric
  sub-labels like `32.4 dB / 0.941`, rotated 90° left row labels if needed).

## 4. Core Visual Primitives
- `real-rgb-crop`: Synchronized aligned RGB result tiles (never stretched)
- `roi-callout-box`: Crisp 2px colored rectangle overlaid on source image
- `leader-lines`: Thin straight connector lines linking ROI box corners to zoom patch
- `metric-caption-bar`: Compact translucent white/dark pill for per-tile quantitative score
- `ours-column-emphasis`: Bold header + 2.5px accent bar framing the proposed method
