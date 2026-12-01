# Mode 2: Search, Browse & Instantiate Bricks (检索与换肤定制)

Use this workflow when the user wants to explore the brick library, generate a visual contact-sheet catalog, or instantiate a single customized SVG/PNG brick for direct drag-and-drop into PowerPoint, Illustrator, Keynote, or Figma.

---

## Step 1: Search or Catalog

- **Keyword / Category Search**:
  ```bash
  python3 "<SKILL_ROOT>/scripts/search_bricks.py" -q "<keywords>"
  python3 "<SKILL_ROOT>/scripts/search_bricks.py" --show <brick_id>
  ```
- **Visual Contact-Sheet Catalog** (great when the user asks "库里都有什么模块？"):
  ```bash
  uv run --with resvg-py --with Pillow python "<SKILL_ROOT>/scripts/render_catalog.py" \
    --theme cvpr_blue \
    --out-svg local-outputs/catalog/figbricks_catalog.svg \
    --out-png local-outputs/catalog/figbricks_catalog.png
  ```
  Inspect `figbricks_catalog.png` via `read_file` and share the file paths with the user.

---

## Step 2: Instantiate Customized Single Brick

When the user asks for a customized standalone module (e.g., "给我一个 5 层的青色 3D 特征图 SVG，标注 `F_3 (H/8 × W/8 × 256)`"):
1. Pick the matching `brick_id` and inspect its `paramsSchema` with `--show`.
2. Render with `render_brick.py`:
   ```bash
   uv run --with resvg-py --with Pillow python "<SKILL_ROOT>/scripts/render_brick.py" \
     <brick_id> \
     --theme <preset> \
     --w <width> --h <height> \
     --params '<json_params>' \
     --out-svg "local-outputs/<project>/<name>.svg" \
     --out-png "local-outputs/<project>/<name>.png"
   ```
3. Visually verify `<name>.png` with `read_file` (check text fit, margins, legibility) and deliver both the editable `.svg` and preview `.png` paths.
