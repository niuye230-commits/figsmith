# Spec `nips_arch_001`: Modular Transformer / State-Space Block Architecture

- **Venue / Fit**: NeurIPS / ICLR full text-width (`1400 x 720`, aspect ~1.94:1)
- **Domains**: `machine-learning`, `llm`, `architecture`, `sequence-modeling`

## 1. Functional Role
Clean architectural diagram (`module_architecture`) contrasting a high-level
stacked backbone on the left (`N x Layer`) with an expanded single-block
zoom-in on the right showing exact residual stream, normalization, token mixer
(Attention / SSM / MoE), and FFN routing.

## 2. Layout Skeleton
- **Two-Panel Split (30% : 70%)**:
  - Left panel `(a) Overall Backbone`: compact vertical stack (`Embedding -> N x Block -> LM Head`) with an explicit zoom-callout trapezoid linking one block to the right panel.
  - Right panel `(b) Proposed Block`: clean bottom-to-top residual stream (`RMSNorm -> Mixer -> + -> RMSNorm -> SwiGLU/MoE -> +`) with crisp orthogonal bypass rails on the left margin.
- **Spacing**: Generous `24–32px` breathing room around every operator badge so
  arrows never graze box borders.

## 3. Color Palette & Typography
- **Primary**: `#2B5B84` (norm & linear projections), `#0D9488` (FFN / routing)
- **Accent (Proposed Novelty)**: `#D97706` stroke + `#FEF3C7` soft fill on the
  proposed mixer / gating sub-block.
- **Neutral**: `#F8FAFC` panel backdrop, `#E2E8F0` standard blocks, `#0F172A` text.
- **Typography**: `Arial` (`Bold` 18px block labels, `Regular` 16px dim tags
  `[B, L, D]` and multiplier pill `x N`).

## 4. Core Visual Primitives
- `zoom-callout-trapezoid`: Translucent tapered connector linking macro block to micro view
- `orthogonal-skip-rail`: Left-side vertical residual bypass into circular `⊕` node
- `operator-badge`: Circular `⊕`, `⊗`, `SiLU` badges with consistent diameter
- `stack-multiplier-bracket`: Side curly/square bracket annotated `N x`
- `token-sequence-strip`: Horizontal input embedding pills at bottom entry
