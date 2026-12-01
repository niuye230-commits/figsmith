# FigBricks 模块与组合配方手册 (`CATALOG.md`)

> 本文档由 `scripts/render_catalog.py --out-md` 自动生成，与 [registry.json](skills/figbricks/library/registry.json) 实时同步。
> 当前收录：**46 个通用模块**（**32 个 Layer 1 最小原子** + **14 个 Layer 2 组合配方**）。

- 在线交互式浏览器图鉴：[https://niuye230-commits.github.io/figsmith/](https://niuye230-commits.github.io/figsmith/)（支持实时搜索、5 套主题换肤、一键复制 SVG / 下载 `.svg` / 导出给其他 AI / 拖拽添加自定义素材；本地离线版：[docs/index.html](docs/index.html)）
- 静态总览图：[docs/catalog_preview.png](docs/catalog_preview.png)
- 查看任意模块详细 JSON 参数：`python3 skills/figbricks/scripts/search_bricks.py --show <brick_id>`

---

## Layer 1：最小原子图元（32 Atoms）

不可再分的最小矢量原语（静态换肤图标/算子 + 防变形参数化几何块），拼装新图时可自由组合与一键换肤。

### 注意力交互 (Attention)

| 模块 ID | 类型 | 默认尺寸 | 关键参数 (`params`) | 锚点 (`ports`) | 用途说明 |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `icon_attention` | static | 52×52 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Compact bipartite weighted interaction glyph representing self- or cross-attention. |

### 网络主干 / 通用块 (Backbone & Blocks)

| 模块 ID | 类型 | 默认尺寸 | 关键参数 (`params`) | 锚点 (`ports`) | 用途说明 |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `rect_block` | parametric | 124×56 | `title`='Block', `subtitle`, `badge`, `variant`='card', `orientation`='horizontal', +5 more | `bottom`, `bottom_left`, `bottom_right`, `left` (+4) | Single indivisible rectangle/pill/header box supporting horizontal or 90-deg vertical rotated text, math subscripts, and corner badges. |
| `trapezoid_block` | parametric | 100×82 | `direction`='right', `taper`=0.22, `title`='Encoder', `subtitle`, `accent_bar`=True, +3 more | `bottom`, `left`, `right`, `top` | Single directional trapezoid atom (right/left/up/down). Combine two opposing trapezoids + arrow to build LoRA / bottleneck adapters. |

### 状态徽章 / 损失 / 色条 (Badges & Scales)

| 模块 ID | 类型 | 默认尺寸 | 关键参数 (`params`) | 锚点 (`ports`) | 用途说明 |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `colorbar_scale` | parametric | 42×92 | `orientation`='vertical', `min_label`='0.0', `max_label`='1.0' | `bottom`, `left`, `right`, `top` | Clean vertical or horizontal gradient colorbar legend with min/max tick labels (e.g. 0.0 to 1.0). |
| `icon_fire` | static | 26×26 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Flame status badge indicating trainable / fine-tuned parameters. |
| `icon_lock` | static | 26×26 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Closed padlock status icon indicating frozen or fixed pretrained weights. |
| `icon_snowflake` | static | 26×26 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Snowflake status badge indicating frozen / stop-gradient pretrained weights. |
| `icon_unlock` | static | 26×26 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Open padlock status icon indicating trainable or fine-tuned parameters. |
| `loss_badge` | parametric | 96×40 | `symbol`='L_total', `subtitle`, `shape`='pill', `orientation`='horizontal', `dashed`=False | `bottom`, `left`, `right`, `top` | Rounded pill or hexagonal supervision loss node with italic math subscript support (e.g. L_align). |

### 重复容器框 (Containers)

| 模块 ID | 类型 | 默认尺寸 | 关键参数 (`params`) | 锚点 (`ports`) | 用途说明 |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `stacked_frame` | parametric | 240×140 | `stacks`=3, `title`='Backbone Block', `count_label`='N blocks', `fill`, `stroke` | `bottom`, `left`, `right`, `top` | Layered repeating rounded container frame indicating N repeated stages or blocks. |

### 真实数据 / 分布图槽 (Data & Curves)

| 模块 ID | 类型 | 默认尺寸 | 关键参数 (`params`) | 锚点 (`ports`) | 用途说明 |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `data_slot` | parametric | 100×92 | `label`='Input Image', `sublabel`='H x W x 3', `slot_type`='image', `imagePath`, `border`=True, +1 more | `bottom`, `left`, `right`, `top` | Standardized container for embedding real RGB photographs, segmentation masks, or statistical plots (or showing a crisp vector placeholder). |
| `distribution_curve` | parametric | 96×54 | `mode`='dual_overlap', `label`, `show_axis`=True | `bottom`, `left`, `right`, `top` | Inline unimodal, bimodal, or dual-overlap probability density curve for uncertainty, JSD, or calibration figures. |

### 语义图标 / 节点 (Icons & Nodes)

| 模块 ID | 类型 | 默认尺寸 | 关键参数 (`params`) | 锚点 (`ports`) | 用途说明 |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `icon_database` | static | 48×54 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Layered cylinder icon representing a dataset, memory bank, feature queue, or retrieval index. |
| `icon_dot` | static | 18×18 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Compact circular node representing an object query, matched embedding, or graph vertex. |
| `icon_robot` | static | 36×36 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Clean robot icon representing an LLM, MLLM, or autonomous agent response. |
| `icon_star` | static | 24×24 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Five-point star marker representing a class centroid, prototype, object query, or sampling location. |
| `icon_user` | static | 36×36 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Clean user avatar icon for human prompts, annotations, or interactive queries. |

### 算子 / 箭头 / 括号 (Operators & Flow)

| 模块 ID | 类型 | 默认尺寸 | 关键参数 (`params`) | 锚点 (`ports`) | 用途说明 |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `curly_brace` | parametric | 120×22 | `direction`='down', `stroke_width`=1.8 | `bottom`, `left`, `right`, `top` | Clean directional curly brace pointing down, up, left, or right for grouping terms or feature splits. |
| `icon_block_arrow` | parametric | 36×24 | `direction`='right', `fill`, `stroke`, `shaft_ratio`=0.44, `head_ratio`=0.42 | `bottom`, `left`, `right`, `top` | Distortion-free 4-directional thick filled block arrow (direction: right, left, up, down). |
| `icon_cycle` | static | 30×30 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Double-arc circular iteration icon representing diffusion denoising steps (×T), iterative refinement, or feedback loops. |
| `op_add` | static | 32×32 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Circular element-wise addition / residual sum operator badge. |
| `op_circle_badge` | parametric | 32×32 | `symbol`='C', `italic`=False, `math`=True | `bottom`, `left`, `right`, `top` | Reusable circular operator or loss badge accepting any symbol with math subscript support (e.g. C, M, S, σ, L_u, L_s). |
| `op_concat` | static | 34×34 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Circular feature/channel concatenation operator showing two merged feature streams. |
| `op_dot` | static | 32×32 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Circular element-wise Hadamard dot product operator badge (⊙). |
| `op_mul` | static | 32×32 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Circular element-wise / matrix multiplication and gating operator badge. |
| `op_sub` | static | 32×32 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Circular element-wise subtraction / difference operator badge. |

### 传感器 / 极坐标设备 (Devices)

| 模块 ID | 类型 | 默认尺寸 | 关键参数 (`params`) | 锚点 (`ports`) | 用途说明 |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `icon_camera` | static | 52×42 | 主题色 token 换肤 | `bottom`, `left`, `right`, `top` | Clean vector RGB camera / optical imaging sensor icon. |
| `polar_grid` | parametric | 92×92 | `rings`=4, `sectors`=8, `show_queries`=True | `bottom`, `left`, `right`, `top` | Concentric polar coordinate / radar grid with radial spokes and optional highlighted ray query dots. |

### 网格 / 矩阵 / 序列 (Matrices & Grids)

| 模块 ID | 类型 | 默认尺寸 | 关键参数 (`params`) | 锚点 (`ports`) | 用途说明 |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `matrix_grid` | parametric | 92×106 | `rows`=4, `cols`=4, `gap`=2.5, `row_labels`, `col_labels`, +3 more | `bottom`, `left`, `right`, `top` | Unified 2D cell grid atom: set gap>0 for ViT patch grids or gap=0 with row_labels/col_labels/values for Cost, Transport, Attention, or Similarity matrices. |

### 张量 / 3D 特征 / BEV (Tensors & 3D)

| 模块 ID | 类型 | 默认尺寸 | 关键参数 (`params`) | 锚点 (`ports`) | 用途说明 |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `bev_plane` | parametric | 116×42 | `color`, `skew`=24.0, `thickness`=10.0, `label` | `bottom`, `left`, `right`, `top` | Single isometric horizontal BEV or perspective feature plane (flat sheet with thickness=0 or thin 3D extruded slab). Stack via bev_plane_stack composite. |
| `cuboid_3d` | parametric | 36×76 | `orientation`='vertical', `face_size`=13.0, `color`, `stroke`, `depth_x`=12.0, +2 more | `bottom`, `left`, `right`, `top` | Single isometric 3D cuboid/feature slab atom. Stack multiple cuboid_3d atoms (see tensor_stack_3d composite) to form multi-channel feature stacks. |
| `voxel_cube` | parametric | 84×82 | `subdiv`=3, `highlight_cell`=True, `show_points`=False | `bottom`, `left`, `right`, `top` | Isometric subdivided 3D voxel volume grid cube with optional highlighted active voxel cell or interior LiDAR points. |

---

## Layer 2：可复用组合配方 / 装配参考（14 Composites）

全部由 Layer 1 原子通过声明式 `.composite.json` 拼装而成。在 `assembly.json` 中可直接一行调用，**编译时会自动展开为独立可编辑的原子节点与内部连线**；也可以直接打开对应的 `.composite.json` 作为装配参考。

| 组合 ID | 底层复用原子 (`usesAtoms`) | 默认尺寸 | 可调参数 (`params`) | 用途与结构说明 |
| :--- | :--- | :---: | :--- | :--- |
| `bev_plane_stack` | `bev_plane` | 116×68 | 随主题自动换肤 | Reference composite stacking three atomic bev_plane sheets vertically with progressive depth shading. |
| `conv_bn_pair` | `rect_block` | 56×170 | `label_1`, `label_2`, `color_1`, `color_2`, `font_size` | Reference composite placing two vertical atomic rect_block strips side-by-side (e.g. Conv \| Batch Norm). |
| `diagonal_bar_stack` | `cuboid_3d` | 116×62 | `color` | Reference composite placing three parallel 45-degree receding diagonal cuboid_3d feature bars side-by-side (e.g. DINO/SAM spatial feature tokens). |
| `embedding_cluster` | `icon_dot` + `icon_star` | 116×104 | 随主题自动换肤 | Reference composite placing an atomic icon_star prototype surrounded by four icon_dot sample embeddings with inward pull arrows. |
| `encoder_decoder_3d` | `cuboid_3d` | 176×88 | 随主题自动换肤 | Reference composite wiring six atomic cuboid_3d slabs into a 3D downsampling-upsampling Encoder-Decoder backbone. |
| `feature_matrix_rows` | `rect_block` | 114×62 | `dim_label`, `c1`, `c2`, `c3`, `c4` (+1) | Reference composite stacking thin horizontal atomic rect_block rows with a centered matrix dimension label (e.g. M x d, C x d). |
| `feature_pyramid` | `rect_block` | 116×106 | `l1`, `l2`, `l3`, `l4` | Reference composite stacking four atomic rect_block bricks of progressively wider widths (P5 -> P2). |
| `hourglass_bowtie` | `rect_block` + `trapezoid_block` | 76×80 | `label` | Reference composite joining two opposing vertical atomic trapezoid_block bricks into a classic hourglass / Stable Diffusion U-Net icon. |
| `lora_bottleneck` | `trapezoid_block` | 116×78 | `left_label`, `right_label`, `title`, `title_position`, `fill` (+1) | Reference composite wiring two atomic trapezoid_block instances (down-projection A -> up-projection B) with an arrow inside a dashed frame. |
| `ot_matrix_pair` | `icon_block_arrow` + `matrix_grid` | 254×132 | 随主题自动换肤 | Reference composite combining two atomic matrix_grid bricks and an icon_block_arrow inside a dashed alignment frame. |
| `prompt_response_pair` | `icon_robot` + `icon_user` + `rect_block` | 190×104 | `prompt_text`, `response_text` | Reference composite combining icon_user, icon_robot, and two rect_block message bubbles inside a dashed prompt panel. |
| `tensor_stack_3d` | `cuboid_3d` | 88×76 | 随主题自动换肤 | Reference composite layering four atomic cuboid_3d slabs into a multi-channel 3D feature tensor stack. |
| `token_sequence` | `rect_block` | 136×34 | `first_label` | Reference composite placing six atomic rect_block cells horizontally (highlighted [CLS] token + 5 feature tokens). |
| `transformer_layer_stack` | `rect_block` | 168×156 | `header`, `l1`, `l2`, `l3` | Reference composite stacking three atomic rect_block layers (Self-Attention -> Cross-Attention -> FFN) wired vertically inside a dashed xL frame. |

---

## 内联富文本与公式能力（`assembly.json -> annotations`）

- **普通上下标（`math: true`）**：支持 `x_s`, `M_{obj}`, `k_s^T`, `)^ρ`（含希腊字母与花括号）自动渲染为真实 SVG `<tspan>` 上下标。
- **彩色底纹高亮富文本（`spans`）**：单行混排粗斜体、颜色与彩色胶囊高亮（如 `{"text": "[SEG]", "bg": "#D8B4FE", "bold": true}`）。
- **堆叠矩阵/分式公式（`mathBlock`）**：支持 `pmatrix`（圆括号多行向量/矩阵）、`bmatrix`（方括号矩阵）、`frac`（上下分式）。
