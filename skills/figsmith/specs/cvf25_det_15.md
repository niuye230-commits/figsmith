# Spec `cvf25_det_15`: Unified Open-World & Open-Vocabulary Detector with Attribute Distributions

- **Venue / Fit**: CVPR 2025 (double-column, aspect ~3.15:1)
- **Domains**: `cv`, `computer-vision`, `object-detection`, `open-vocabulary`, `open-world`
- **Visual Inspiration Reference**: *OW-OVD: Unified Open World and Open Vocabulary Object Detection* (CVPR2025, Fig.2)

## 1. Functional Role
Wide unified Open-World and Open-Vocabulary object detection diagram showing LLM attribute prompting (left), Vision-Text contrastive encoding (center), and Jensen-Shannon Divergence (JSD) attribute distribution selection (right).

## 2. Layout Skeleton
Single-container rounded horizontal frame partitioned into three clean columns (26% : 40% : 34%). Left column stacks dashed LLM Prompt/Response boxes above `Training Dataset` thumbnails. Center pairs top `Pretrained Text Encoder` + similarity matrix grid with bottom `Vision Backbone -> Contrastive Head / Box Head`. Right column visualizes smooth overlapping bell curves representing attribute similarity distributions and JSD selection.

## 3. Color Palette & Typography
- **Primary**: `#5B8DBE`, `#D6E6F4`
- **Accent**: `#E07A5F`, `#E9C46A`
- **Neutral**: `#FFFFFF`, `#F8FAFC`, `#1E293B`
- **Styling & Typography Notes**: Ultra-restrained editorial palette: pale sky-blue (`#5B8DBE`, `#D6E6F4`) for encoders and heads, soft coral (`#E07A5F`) and muted gold (`#E9C46A`) for positive matrix cells and distribution curves, with thin dark-slate borders (`#1E293B`) on pure white.

## 4. Core Visual Primitives
`llm-prompt-response-bubbles` (dashed rounded cards with minimal user/robot icons), `attribute-similarity-matrix` (clean 4x5 grid with coral positive highlight), `jsd-distribution-curves` (paired overlapping Gaussian curves labeled `JSD`).
