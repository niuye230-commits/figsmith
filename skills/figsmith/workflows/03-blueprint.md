# Mode 3: Blueprint (Fact-Checked Planning, Track Selection & Single Approval Gate)

Always complete this stage **before** authoring `assembly.json`, authoring
`scene.json`, or generating Track 3 concept images — unless the user explicitly
instructed to skip confirmation.

---

## 1. Manuscript / Source Fact-Check (Zero Hallucination)

Extract and verify directly from the user's method text, equations, code, or
uploaded source image (Entry B):
- Exact module/component names and acronyms (e.g., `Cross-Scale Query Decoder`)
- Exact mathematical symbols, loss terms (e.g., `L_cls`, `L_box`, `L_mask`), and
  tensor shapes (e.g., `B x N x C`, `H/8 x W/8`)
- Data flow semantics: **solid arrows** = inference/forward pass; **dashed arrows**
  = training-only supervision, gradient flow, or skip/residual paths
- Freeze/Train state if applicable (e.g., frozen backbone vs. trainable adapter)
- List any ambiguous or missing details explicitly as open questions instead of
  guessing.

---

## 2. Physical Dimension & Unified Scale Budget

Select the target FigSmith canvas width (`TARGET_WIDTH`) up front so **Track 1
(`figbricks`) and Track 2 (Direct `scene.json`) produce identical print
readability** in PPTX, Figma, and SVG:

| Venue & Column Fit | Physical Width | Target `scene.json` Width (`--target-width`) | Typical Height | Minimum Editor Font Size |
| :--- | :---: | :---: | :---: | :---: |
| **CVPR / ICCV / ECCV Double-Column** | ~174 mm | **`1600`** | `720–880` | `>= 16` |
| **NeurIPS / ICML Full Text-Width** | ~140 mm | **`1400`** | `640–820` | `>= 16` |
| **CVPR / ICCV Single-Column** | ~83 mm | **`840`** | `680–960` | `>= 14–16` |

- When using **Track 1 (`figbricks`)**, you may lay out `assembly.json` on its
  natural modular grid (e.g., `1100–1300 px` wide with default brick sizes), then
  pass **`--target-width <1600|1400|840>`** to `assembly_to_scene.py` so canvas,
  stroke widths, radii, and font sizes scale uniformly to FigSmith's print budget.

---

## 3. Deterministic Build Track Selection (Run `figbricks` Coverage Audit)

Before presenting the Blueprint, pick **exactly one** Build Track:

1. **Audit `figbricks` coverage** *(if companion `figbricks` is installed)*:
   Run `figbricks/scripts/search_bricks.py` against the planned modules and
   estimate brick coverage (built-in 46 bricks + `~/.cache/figsmith/user_bricks/`).
2. **Apply the strict Track Decision Rule**:
   - **Track 1 — FigBricks Modular Assembly** *(Default Workhorse)*:
     Choose when `figbricks` is installed **AND** the figure is a modular
     architecture / pipeline / module zoom / training diagram with **≥ 70% brick
     coverage**. Triage uncovered items cleanly:
     - **Reusable general primitive** (e.g., 3DGS camera frustum, point-cloud
       slice, robotic arm icon) → propose adding it once to
       `~/.cache/figsmith/user_bricks/` (auto-growing library) before assembly.
     - **One-off bespoke shape** → inline via `raw_svg` escape hatch in
       `assembly.json` (never pollute the library, never block drafting).
   - **Track 2 — Direct Scene IR (`scene.json`)**:
     Choose for qualitative comparison grids (multi-image crops + zoom-ins),
     text/formula comparison tables, bespoke artistic curves/gradients, brick
     coverage **< 50%**, or when `figbricks` is not installed (`--without-bricks`).
   - **Track 3 — AI Raster Concept / Asset First** *(Strict Opt-In)*:
     Offer/recommend **ONLY** when the host has native image generation
     (`image-generator` / `generate_image` / `$imagegen`) **AND**:
     - User explicitly asked to explore 2–3 visual concepts first (**Layout
       Exploration** → user picks 1 → rebuild 100% cleanly via Track 1 or 2), OR
     - Figure needs realistic 3D scenes / Teaser art / embodied visuals
       (**Hybrid Illustration** → generate **text-free** artwork for
       `data_slot`/`image`, then overlay native vector arrows & editable text via
       Track 1 or 2).
     *(Do NOT ask about Track 3 on standard modular architectures or on Claude Code.)*

---

## 4. Present the Single Consolidated Blueprint Gate (5-Line Decision Card)

Merge all approvals into **ONE** crisp message so the user can say "OK / 同意"
and immediately proceed to build & export:

```markdown
### Blueprint Decision Card
1. **参考风格 (Style Reference)**：`cvf_det_001`（默认推荐：蓝橙左→右双分支）｜备选：`cvf_seg_004`（上下双层）、`nips_arch_001`（冷静靛灰），或直接贴一张你喜欢的图替换
2. **构建赛道 (Build Track)**：推荐 **Track 1（FigBricks 积木拼装，覆盖率 ~90%）** → 桥接 `scene.json`（`--target-width 1600`）
   *(若是 Teaser/写实 3D 场景则推荐 Track 3 混合插画；若是定性对比多图网格则推荐 Track 2 原生直写)*
3. **积木缺口 (Brick Gaps)**：无缺口（或：建议沉淀 1 个通用积木 `camera_frustum_2d` 到 `~/.cache/figsmith/user_bricks/` + 1 处一次性 `raw_svg`）
4. **交付格式 (Target Deliverable)**：请确认仅导出 **`PPTX`** / **`Figma`** / **`Image (SVG+PNG)`** 中的哪一项（若你前文已指定则直接锁定）
5. **画布与排除项 (Canvas & Exclusions)**：CVPR 双栏 `1600 × 760`；画布内不含图题/Caption、无装饰阴影、无虚构指标
```

Follow the Decision Card with the **Zone-by-Zone Content Map** (exact panel
order, module names, verified symbols/tensor shapes, solid vs. dashed arrow
semantics) and any open manuscript questions.

Wait for user approval (or edits) before entering the Build & Mode 4 Export phase.
*(For Entry B — converting an existing uploaded image — keep this Gate ultra-short:
just confirm extracted text/symbols, Track 1 vs. Track 2, and target format.)*
