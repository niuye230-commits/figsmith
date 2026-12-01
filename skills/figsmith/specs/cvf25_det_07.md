# Spec `cvf25_det_07`: Multi-Scale Feature Multiplexing Network for Small Object Detection

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~2.32:1)
- **Domains**: `cv`, `computer-vision`, `object-detection`, `small-object`, `remote-sensing`
- **Visual Inspiration Reference**: *DM-EFS: Dynamically Multiplexed Expanded Features Set Form for Robust and Efficient Small Object Detection* (ICCV2025, Fig.3)

## 1. Functional Role
Dense multi-scale feature multiplexing architecture for aerial/remote-sensing small object detection, combining an explicit top scale-selection schedule matrix with a bottom multi-level cross-scale fusion lattice.

## 2. Layout Skeleton
Two-tier horizontal layout framed in soft gray rounded containers. Far-left shows aerial `Input(I)` and far-right shows `Ground Truth` & `Output(O)` detection overlay. Top tier pairs a lavender/sage scale predictor (`L_srp`, `s_min..s_max`) with a crisp embedded tabular binary routing matrix `Omega`. Bottom tier renders a 4-row x 5-column feature lattice connected by diagonal cross-scale arrows and circular addition badges feeding a vertical detection head.

## 3. Color Palette & Typography
- **Primary**: `#A8D5BA`, `#F9E29C`
- **Accent**: `#D4B5E8`, `#E07A5F`
- **Neutral**: `#F8FAFC`, `#CBD5E1`, `#334155`
- **Styling & Typography Notes**: Gentle academic pastels: pale mint-sage (`#A8D5BA`) for scale prediction blocks, butter-yellow (`#F9E29C`) for multiplexed feature layers, soft lavender (`#D4B5E8`) for loss/control modules, and subtle gray grid lines (`#CBD5E1`) preventing visual clutter in dense lattices.

## 4. Core Visual Primitives
`inline-binary-schedule-table` (compact embedded matrix showing active scale indices), `multi-scale-lattice-grid` (4x5 vertical feature bars linked by orthogonal and diagonal arrows), `aerial-rgb-input-output` (remote-sensing RGB crops with dense small-object overlays).
