# Mode 3: Blueprint (Fact-Checked Planning & Approval Gate)

Always complete this stage **before** generating concept images or authoring
`scene.json`, unless the user explicitly instructed to skip confirmation.

## 1. Manuscript Fact-Check (Zero Hallucination)

Extract and verify directly from the user's method text, equations, or code:
- Exact module/component names and acronyms (e.g., `Cross-Scale Query Decoder`)
- Exact mathematical symbols, loss terms (e.g., `L_cls`, `L_box`, `L_mask`), and
  tensor shapes (e.g., `B x N x C`, `H/8 x W/8`)
- Data flow semantics: **solid arrows** = inference/forward pass; **dashed arrows**
  = training-only supervision, gradient flow, or skip/residual paths
- Freeze/Train state if applicable (e.g., frozen backbone vs. trainable adapter)
- List any ambiguous or missing details explicitly as open questions instead of
  guessing.

## 2. Physical Dimension & Typography Budget

Choose canvas size in `scene.json` units so editing and final print scaling stay clean:
- **CVPR / ICCV / ECCV double-column (~174 mm)**: default canvas `1600 x 720` to `1600 x 880` (`aspect ~2.0–2.3:1`)
- **CVPR / ICCV single-column (~83 mm)**: default canvas `840 x 700` to `840 x 960`
- **NeurIPS / ICML full text-width (~140 mm)**: default canvas `1400 x 640` to `1400 x 820`
- **Minimum editor font size**: `>= 16` canvas units (body labels 16–18, module
  titles 18–20, stage headers 20–24) so text remains crisp at journal print scale.

## 3. Present Textual Structural Blueprint (Mandatory Gate)

Present a crisp, scannable blueprint containing:
1. **Target Venue, Physical Width & Selected Output Format(s)**:
   - Confirm the user's chosen deliverable(s) — **do NOT default to exporting all three**:
     - `PPTX` (cross-platform native editable `.pptx`)
     - `Figma` (native editable Figma frame via MCP)
     - `Image` (publication `.svg` + high-DPI `.png`)
   - Only run multiple exporters if the user explicitly requests them.
2. **Adopted Style Contract** (which `spec_id` supplies layout vs. palette vs. primitives)
3. **Zone-by-Zone Content Map** (exact panel order, module boxes, verified symbols/shapes,
   arrow semantics)
4. **Explicit Exclusions** (no redundant figure title/caption inside canvas, no
   decorative shadows/neon glow, no fabricated metrics)
5. **Host Execution Path Preview**:
   - Antigravity / Codex: ask if user wants 2–3 quick raster layout proposals first
     or direct vector compilation.
   - Claude Code / Desktop: proceed directly from approved blueprint to Scene IR
     vector compilation (and optionally render 2 SVG layout variants for choice).

Wait for user approval (or requested edits) before entering Mode 4.
