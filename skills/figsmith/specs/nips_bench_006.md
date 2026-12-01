# Spec `nips_bench_006`: Benchmark Construction & Evaluation Pipeline

- **Venue / Fit**: NeurIPS Datasets & Benchmarks full text-width (`1480 x 620`, aspect ~2.39:1)
- **Domains**: `machine-learning`, `benchmarks`, `evaluation`, `datasets`

## 1. Functional Role
Horizontal data curation & evaluation funnel (`benchmark_overview`,
`pipeline_overview`) showing how raw sources are collected, filtered/annotated
(automated + human verification), stratified into task splits, and scored
against candidate models.

## 2. Layout Skeleton
- **4-Stage Horizontal Funnel (`22% : 26% : 26% : 26%`)**:
  - Stage 1 `Data Sourcing`: stacked source pills (e.g., Papers, Code, Real Logs) with raw count badge.
  - Stage 2 `Filtering & QA`: sequential vertical gates (Dedup -> Automated Check -> Human Audit) with explicit pass/reject indicator.
  - Stage 3 `Task Taxonomy`: structured 2x2 or 3-pill category summary card with verified dataset statistics.
  - Stage 4 `Evaluation Harness`: Model under test -> Metric Rubric -> Final Leaderboard / Breakdown.
- **Progress Flow**: Top chevron/numbered stage header bar (`Step 1` -> `Step 4`)
  providing unmistakable horizontal scan order.

## 3. Color Palette & Typography
- **Primary**: `#1B4F72` (stage headers & pipeline flow), `#2A9D8F` (verified dataset output)
- **Accent**: `#D97706` (human-in-the-loop quality gate & final evaluation rubric)
- **Neutral**: `#F8FAFC` column panels, `#E2E8F0` inner sub-cards, `#1E293B` ink.
- **Typography**: `Arial` (`Bold` 18px stage banners, `Bold` 16px count badges
  like `12.4k raw -> 3.2k verified`, `Regular` 16px sub-step labels).

## 4. Core Visual Primitives
- `stage-header-chevrons`: Clean numbered top banners unifying the 4 columns
- `filter-gate-stack`: Vertical mini-cards with checkmark / filter funnel icons
- `stat-count-badges`: Compact high-contrast pill tags showing exact dataset counts
- `taxonomy-pill-grid`: Aligned 2-column category badges inside Stage 3
- `human-verify-callout`: Subtle amber highlight box marking manual QA protocol
