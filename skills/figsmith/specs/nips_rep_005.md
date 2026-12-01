# Spec `nips_rep_005`: Representation Space & Contrastive Geometry Diagram

- **Venue / Fit**: ICML / NeurIPS single- or full-width (`1360 x 620`, aspect ~2.19:1)
- **Domains**: `machine-learning`, `representation-learning`, `contrastive`, `theory`

## 1. Functional Role
Conceptual geometry diagram (`representation_diagram`) illustrating latent
space structure: before vs. after alignment, positive pull / negative push
forces, hyperspherical projections, or domain shift adaptation.

## 2. Layout Skeleton
- **Side-by-Side Before/After Comparison**:
  - Left panel `(a) Baseline / Unaligned Space`: overlapping clusters with mixed
    markers and tangled decision boundary.
  - Center transition arrow: labeled with proposed objective (`+ L_align` or `Our Method`).
  - Right panel `(b) Ours / Structured Space`: cleanly separated clusters on a
    dashed circle/manifold with crisp pull (solid inward) and push (dashed outward)
    force vectors around an anchor point.
- **Visual Restraint**: Limit to 3 distinct class shapes/colors (circle, triangle,
  square — colorblind-safe via dual shape+color encoding!).

## 3. Color Palette & Typography
- **Primary**: `#2563EB` (Class A circles), `#059669` (Class B triangles)
- **Accent**: `#D95D39` (Class C squares & anchor highlight)
- **Neutral**: `#FFFFFF` space canvas, `#CBD5E1` subtle manifold boundary ring, `#334155` arrows.
- **Typography**: `Arial` (`Bold` 18px panel captions, `Italic` 16px anchor/positive/negative
  notation `z_i`, `z_i^+`, `z_j^-` with true subscripts/superscripts).

## 4. Core Visual Primitives
- `dual-encoded-scatter`: Distinct geometric markers (circle/triangle/square) per class
- `manifold-ring`: Soft dashed circle/ellipse denoting normalized hypersphere `S^{d-1}`
- `pull-push-vectors`: Solid green/blue attraction arrows vs. dashed red/amber repulsion arrows
- `decision-boundary-curve`: Smooth Bézier separating curve
- `compact-marker-legend`: Horizontal bottom strip mapping shapes/colors & force arrows
