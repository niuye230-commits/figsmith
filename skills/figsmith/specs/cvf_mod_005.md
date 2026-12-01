# Spec `cvf_mod_005`: Fine-Grained Feature Fusion / Cross-Attention Zoom-In

- **Venue / Fit**: CVPR / ICCV single-column (`860 x 820`, aspect ~1.05:1)
- **Domains**: `computer-vision`, `module-design`, `attention`

## 1. Functional Role
Detailed micro-architecture diagram (`module_architecture`) zooming into a
single proposed block (e.g., cross-scale attention, gated fusion, or frequency
modulation) so readers can reproduce exact tensor operations and dimensions.

## 2. Layout Skeleton
- **Primary Flow**: Bottom-to-top or top-to-bottom vertical dataflow inside one
  clean outer rounded frame (`r: 14`, dashed border `#94A3B8`).
- **Dual Input Entry**: Two distinct feature streams (`F_local`, `F_global`)
  enter from left/right (or bottom-left / bottom-right), undergo linear
  projections (`Q`, `K`, `V`), interact via matrix multiply & softmax, and
  recombine with a clean outer residual highway on the far side.
- **Compactness**: Maximum 2–3 columns of operators; every intermediate arrow
  carries an optional muted tensor shape label (`N x d`).

## 3. Color Palette & Typography
- **Primary**: `#1E40AF` (Query/Branch A), `#0F766E` (Key-Value/Branch B)
- **Accent**: `#D95D39` on the novel gating / modulation operator box.
- **Neutral**: `#FFFFFF` inner cards, `#F1F5F9` outer module frame, `#334155` arrows.
- **Typography**: `Arial` (`Bold` 18px op names like `Softmax`, `Conv 1x1`, `LN`;
  `Italic` 16px for math symbols `Q`, `K`, `V`, `W_g` with true subscripts).

## 4. Core Visual Primitives
- `operator-badge`: Circular vector badges (`⊕`, `⊗`, `©` for concat, `σ` for sigmoid)
- `matrix-block`: Lightweight striped rectangle representing attention affinity map
- `orthogonal-skip-rail`: Clean side bypass rail with rounded or crisp 90° corners
- `outer-dashed-frame`: Single enclosing module border with top-left title pill
- `tensor-shape-tag`: Muted `#64748B` shape annotation placed cleanly beside arrows
