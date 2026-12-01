# CVPR / ICCV / ECCV Visual Style Guide (`cvpr_sans`)

Original publication design guide synthesized for Computer Vision papers
(object detection, segmentation, 3D perception, multimodal VLMs, restoration).

## 1. Physical Dimensions & Column Budgeting

- **Double-column figure (`figure*`)**: ~`174 mm` width (`6.85 in`). Ideal aspect
  ratio `2.0:1` to `2.5:1` (`scene.json` canvas `1600 x 720` to `1600 x 800`).
- **Single-column figure (`figure`)**: ~`83 mm` width (`3.27 in`). Avoid packing
  more than 3 horizontal stages; prefer vertical flow (`840 x 760` to `840 x 960`).
- **Print readability rule**: At `174 mm` physical width, a `1600`-unit canvas
  scales `16` canvas units to ~`4.9 pt` if mapped 1:1 — therefore use **18–22**
  canvas units for primary module labels and **16** minimum for secondary tensor
  annotations so nothing drops below ~`6–7 pt` in final print.

## 2. Structural & Visual Idioms of Top CV Figures

- **Left-to-Right Pipeline Backbone**: Real RGB input thumbnail on the far left
  -> feature extractor (pyramid / 3D tensor blocks) -> core novel module
  (highlighted!) -> prediction output overlay (bboxes / masks / depth map) on the right.
- **Two-Tier Separation**: Place inference path along the crisp horizontal main
  trunk (solid arrows); isolate training-only losses, teacher branches, or
  auxiliary decoders in a dashed light-tinted zone (`dash: "6 4"`) above or below.
- **Novelty Spotlight**: Render baseline/standard blocks (e.g., frozen ViT, ResNet,
  standard FPN) in cool neutral slate (`#F1F5F9` fill, `#64748B` stroke); reserve
  the saturated accent hue strictly for the paper's proposed module.
- **Real RGB / Qualitative Data Hygiene**: Only genuine input images, feature
  heatmaps, or visual predictions may be raster `image` nodes. Never paste
  screenshots of text or boxes.
- **Zoom-In Callouts**: For qualitative comparison grids, draw crisp thin ROI
  rectangles on the full image and link them via clean leader lines to enlarged
  side/bottom inset crops.

## 3. Recommended Colorblind-Safe Academic Palettes

| Palette Name | Primary Structural | Novelty Accent | Secondary Contrast | Neutral Surfaces & Borders |
| :--- | :--- | :--- | :--- | :--- |
| **CVF Slate-Cobalt** | `#1B4F72`, `#2E86AB` | `#D95D39` (Burnt Coral) | `#2A9D8F` (Teal) | `#F8FAFC`, `#E2E8F0`, `#475569` |
| **ICCV Indigo-Amber** | `#2C3E7B`, `#5C7AEA` | `#E07A2B` (Warm Amber) | `#3B8B6E` (Sage) | `#F4F6FA`, `#CBD5E1`, `#334155` |
| **Minimalist Graphite** | `#1E293B`, `#475569` | `#2563EB` (Royal Blue) | `#DC2626` (Alert Red) | `#FFFFFF`, `#F1F5F9`, `#94A3B8` |

## 4. Typography & Stroke Hierarchy

- **Font Stack**: `Arial` / `Helvetica` (fallback `Liberation Sans`). Use `Bold`
  for module titles, `Regular` for annotations, `Italic` for scalar variables.
- **Stroke Hierarchy**: Stage dashed containers `1.5–2.0`, module cards `1.5–2.0`,
  main forward arrows `2.2–2.8`, auxiliary/skip arrows `1.5–1.8`.
- **Anti-AI-Slop Rules**: No drop shadows, no neon glow, no glossy 3D bevels, no
  redundant figure titles inside the canvas, no decorative clipart icons where
  clean geometric/tensor primitives communicate better.
