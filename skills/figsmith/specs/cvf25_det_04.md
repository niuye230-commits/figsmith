# Spec `cvf25_det_04`: Multi-Time Inquiry DETR Encoder-Decoder Zoom-In Architecture

- **Venue / Fit**: CVPR 2025 (double-column, aspect ~1.87:1)
- **Domains**: `cv`, `computer-vision`, `object-detection`, `detr`, `attention`
- **Visual Inspiration Reference**: *MI-DETR: An Object Detection Model with Multi-time Inquiries Mechanism* (CVPR2025, Fig.2)

## 1. Functional Role
Clean 2D DETR-family detector overview highlighting a U-shaped multi-layer encoder-decoder interaction alongside an enlarged micro-view of a single Multi-time Inquiry (MI) decoder layer.

## 2. Layout Skeleton
Two-tier vertical composition (42% top zoom-in : 58% bottom full pipeline). Bottom row flows left-to-right: Input RGB + slanted multi-scale pyramid (`1/8..1/64`) -> vertical stack of blue `Encoder Layers` -> horizontal `concat -> linear` bridges -> vertical stack of peach `MI Decoder Layers` -> Output detection photo above right. Top-left dashed box zooms into one MI decoder layer showing 4 parallel Self-Attn / Cross-Attn / FFN inquiry heads merging into `query fusion`.

## 3. Color Palette & Typography
- **Primary**: `#5B9BD5`, `#9DC3E6`
- **Accent**: `#ED7D31`, `#F8CAAC`
- **Neutral**: `#FFFFFF`, `#F4F6F9`, `#1E293B`
- **Styling & Typography Notes**: Classic complementary CVPR pairing: crisp cornflower-blue (`#5B9BD5`, `#9DC3E6`) for all encoder layers and feature tokens, paired exclusively with warm terracotta-peach (`#ED7D31`, `#F8CAAC`) for the proposed MI decoder and object queries. Bottom-left compact 3-item legend.

## 4. Core Visual Primitives
`feature-pyramid-slanted-sheets` (4 skewed translucent feature planes), `u-like-encoder-decoder-bridges` (symmetric layer-to-layer horizontal connectors), `parallel-inquiry-heads-inset` (4 side-by-side mini attention stacks under a shared fusion bar), `token-circle-vs-square-legend` (squares = feature tokens, circles = object queries).
