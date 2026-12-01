# Spec `cvf25_det_05`: Two-Stage Semi-Supervised Super-Teacher DETR Training Protocol

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~2.98:1)
- **Domains**: `cv`, `computer-vision`, `object-detection`, `detr`, `semi-supervised`
- **Visual Inspiration Reference**: *STEP-DETR: Advancing DETR-based Semi-Supervised Object Detection with Super Teacher and Pseudo-Label Guided Text Queries* (ICCV2025, Fig.2)

## 1. Functional Role
Wide two-stage semi-supervised DETR framework showing Stage 1 static teacher pretraining followed by Stage 2 strong/weak augmentation, EMA Super-Teacher updates, and guided query refinement.

## 2. Layout Skeleton
Ultra-wide horizontal flow separated by a subtle vertical dashed divider (20% Stage 1 : 80% Stage 2). Stage 1 stacks `Labeled Data -> Static Teacher`. Stage 2 splits unlabeled data into top `strong augment -> Student` and bottom `weak augment -> Super Teacher (Dynamic + Static)`, converging into three circular loss pills (`Lc`, `Lu`, `Ls`) and a far-right `Query Refinement` column with a bottom-right Frozen/Trainable key.

## 3. Color Palette & Typography
- **Primary**: `#7DA7D9`, `#B8D4F1`
- **Accent**: `#E07A5F`, `#F4C2C2`
- **Neutral**: `#F8FAFC`, `#CBD5E1`, `#334155`
- **Styling & Typography Notes**: Soft pastel sky-blue (`#7DA7D9`, `#B8D4F1`) for Student and query modules contrasted with blush-salmon (`#E07A5F`, `#F4C2C2`) for Teacher/Super-Teacher blocks, plus clean red outer feedback arc for `Guided Queries`.

## 4. Core Visual Primitives
`stage-header-pills` (clean Stage 1 / Stage 2 top badges), `frozen-trainable-flame-snowflake` (tiny flame/snowflake icons on model cards + bottom-right legend), `ema-update-arrow` (vertical EMA link between Student and Super Teacher), `circular-loss-badges` (aligned loss circles).
