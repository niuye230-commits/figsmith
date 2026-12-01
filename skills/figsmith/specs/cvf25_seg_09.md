# Spec `cvf25_seg_09`: Two-Panel Context-Aware Video Instance Segmentation & Matching

- **Venue / Fit**: ICCV 2025 (double-column, aspect ~2.29:1)
- **Domains**: `cv`, `computer-vision`, `segmentation`, `video`, `instance-segmentation`
- **Visual Inspiration Reference**: *CAVIS: Context-Aware Video Instance Segmentation* (ICCV2025, Fig.2)

## 1. Functional Role
Video instance segmentation framework cleanly separated into `(a) Context-aware feature extraction` (combining instance and surrounding background context via edge/context filters) and `(b) Context-aware instance matching` across consecutive frames `t-1`, `t`, `t+1`.

## 2. Layout Skeleton
Two-panel horizontal split (38% `(a)` : 62% `(b)`) separated by a vertical dashed line. Panel (a) runs top-to-bottom from `Input Frame` -> `Context/Edge Filters` -> `Instance` & `Surrounding Features` -> `MLP` -> context-aware queries `Q_t`, with a neat bottom-left symbol key. Panel (b) mirrors two identical frame columns (`t` and `t+1`) with `Segmentation Network -> Transformer Block -> Hungarian Matching -> Class & Mask` linked horizontally by matched instance color dots.

## 3. Color Palette & Typography
- **Primary**: `#64B5F6`, `#81C784`
- **Accent**: `#F4A261`, `#BA68C8`
- **Neutral**: `#FFFFFF`, `#F8FAFC`, `#334155`
- **Styling & Typography Notes**: Fresh, airy pastel coding: sky-blue (`#64B5F6`) for context filters and transformer blocks, soft mint (`#81C784`) for Hungarian matching, warm coral-orange (`#F4A261`) for class/mask heads, and distinct jewel-dot colors tracking individual object identities.

## 4. Core Visual Primitives
`silhouette-instance-icons` (clean vector animal/person silhouettes symbolizing segmented instances), `color-coded-query-dots` (aligned dot rows visually proving consistent identity matching across frames), `bottom-left-operator-legend` (compact gray legend for Background, Concat, Hadamard product).
