#!/usr/bin/env python3
"""Render a 2-tier visual contact-sheet catalog (Atoms + Composite Recipes) for FigBricks."""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common import (
    esc,
    load_brick_meta,
    load_registry,
    namespace_svg_ids,
    render_svg_to_png,
    resolve_library_layers,
    resolve_theme,
    strip_svg_wrapper,
)
from render_brick import instantiate_brick

CATEGORY_LABELS_ZH = {
    "backbone": "网络主干 / 通用块 (Backbone & Blocks)",
    "tensor": "张量 / 3D 特征 / BEV (Tensors & 3D)",
    "sequence": "网格 / 矩阵 / 序列 (Matrices & Grids)",
    "operator": "算子 / 箭头 / 括号 (Operators & Flow)",
    "badge": "状态徽章 / 损失 / 色条 (Badges & Scales)",
    "icon": "语义图标 / 节点 (Icons & Nodes)",
    "attention": "注意力交互 (Attention)",
    "container": "重复容器框 (Containers)",
    "data_slot": "真实数据 / 分布图槽 (Data & Curves)",
    "science_device": "传感器 / 极坐标设备 (Devices)",
    "recipe": "组合配方 / 装配参考 (Composite Recipes)",
}


def build_catalog_markdown(library_dir: Path, user_library_dir: Path | None = None) -> str:
    """Generate a human-readable bilingual Markdown handbook for all bricks in the library."""
    reg = load_registry(library_dir, user_library_dir=user_library_dir)
    bricks = reg.get("bricks", [])
    atoms = [b for b in bricks if b.get("kind") != "composite"]
    composites = [b for b in bricks if b.get("kind") == "composite"]

    lines: list[str] = [
        "# FigBricks 模块与组合配方手册 (`CATALOG.md`)",
        "",
        f"> 本文档由 `scripts/render_catalog.py --out-md` 自动生成，与 [registry.json](skills/figbricks/library/registry.json) 实时同步。",
        f"> 当前收录：**{len(bricks)} 个通用模块**（**{len(atoms)} 个 Layer 1 最小原子** + **{len(composites)} 个 Layer 2 组合配方**）。",
        "",
        "- 交互式浏览器图鉴：[docs/index.html](docs/index.html)（支持实时搜索、5 套主题换肤、一键复制 SVG / 下载 `.svg` / 导出给其他 AI / 拖拽添加自定义素材）",
        "- 静态总览图：[docs/catalog_preview.png](docs/catalog_preview.png)",
        "- 查看任意模块详细 JSON 参数：`python3 skills/figbricks/scripts/search_bricks.py --show <brick_id>`",
        "",
        "---",
        "",
        f"## Layer 1：最小原子图元（{len(atoms)} Atoms）",
        "",
        "不可再分的最小矢量原语（静态换肤图标/算子 + 防变形参数化几何块），拼装新图时可自由组合与一键换肤。",
        "",
    ]

    by_cat: dict[str, list[dict]] = {}
    for a in atoms:
        by_cat.setdefault(a.get("category", "custom"), []).append(a)

    for cat in sorted(by_cat.keys()):
        cat_title = CATEGORY_LABELS_ZH.get(cat, cat)
        lines.append(f"### {cat_title}")
        lines.append("")
        lines.append("| 模块 ID | 类型 | 默认尺寸 | 关键参数 (`params`) | 锚点 (`ports`) | 用途说明 |")
        lines.append("| :--- | :---: | :---: | :--- | :--- | :--- |")
        for entry in sorted(by_cat[cat], key=lambda x: x["id"]):
            meta = load_brick_meta(entry["id"], library_dir, user_library_dir=user_library_dir)
            sz = f"{entry['defaultSize']['w']:g}×{entry['defaultSize']['h']:g}"
            pschema = meta.get("paramsSchema") or {}
            if pschema:
                p_list = []
                for pk, pv in list(pschema.items())[:5]:
                    dval = pv.get("default") if isinstance(pv, dict) else pv
                    if isinstance(dval, str) and len(dval) > 14:
                        dval = dval[:12] + "…"
                    p_list.append(f"`{pk}`={dval!r}" if dval not in ("", [], None) else f"`{pk}`")
                if len(pschema) > 5:
                    p_list.append(f"+{len(pschema)-5} more")
                p_str = ", ".join(p_list)
            else:
                p_str = "主题色 token 换肤"
            ports_str = ", ".join(f"`{p}`" for p in entry.get("ports", [])[:4])
            if len(entry.get("ports", [])) > 4:
                ports_str += f" (+{len(entry['ports'])-4})"
            desc = entry["description"].replace("|", "\\|")
            lines.append(f"| `{entry['id']}` | {entry['kind']} | {sz} | {p_str} | {ports_str} | {desc} |")
        lines.append("")

    lines.extend([
        "---",
        "",
        f"## Layer 2：可复用组合配方 / 装配参考（{len(composites)} Composites）",
        "",
        "全部由 Layer 1 原子通过声明式 `.composite.json` 拼装而成。在 `assembly.json` 中可直接一行调用，**编译时会自动展开为独立可编辑的原子节点与内部连线**；也可以直接打开对应的 `.composite.json` 作为装配参考。",
        "",
        "| 组合 ID | 底层复用原子 (`usesAtoms`) | 默认尺寸 | 可调参数 (`params`) | 用途与结构说明 |",
        "| :--- | :--- | :---: | :--- | :--- |",
    ])

    for entry in sorted(composites, key=lambda x: x["id"]):
        meta = load_brick_meta(entry["id"], library_dir, user_library_dir=user_library_dir)
        sz = f"{entry['defaultSize']['w']:g}×{entry['defaultSize']['h']:g}"
        uses = " + ".join(f"`{u}`" for u in entry.get("usesAtoms", []))
        pschema = meta.get("paramsSchema") or {}
        if pschema:
            p_str = ", ".join(f"`{pk}`" for pk in list(pschema.keys())[:5])
            if len(pschema) > 5:
                p_str += f" (+{len(pschema)-5})"
        else:
            p_str = "随主题自动换肤"
        desc = entry["description"].replace("|", "\\|")
        lines.append(f"| `{entry['id']}` | {uses} | {sz} | {p_str} | {desc} |")

    lines.extend([
        "",
        "---",
        "",
        "## 内联富文本与公式能力（`assembly.json -> annotations`）",
        "",
        "- **普通上下标（`math: true`）**：支持 `x_s`, `M_{obj}`, `k_s^T`, `)^ρ`（含希腊字母与花括号）自动渲染为真实 SVG `<tspan>` 上下标。",
        "- **彩色底纹高亮富文本（`spans`）**：单行混排粗斜体、颜色与彩色胶囊高亮（如 `{\"text\": \"[SEG]\", \"bg\": \"#D8B4FE\", \"bold\": true}`）。",
        "- **堆叠矩阵/分式公式（`mathBlock`）**：支持 `pmatrix`（圆括号多行向量/矩阵）、`bmatrix`（方括号矩阵）、`frac`（上下分式）。",
        "",
    ])
    return "\n".join(lines)


def build_catalog_svg(
    library_dir: Path,
    *,
    user_library_dir: Path | None = None,
    theme_name: str = "cvpr_blue",
    cols: int = 4,
) -> str:
    reg = load_registry(library_dir, user_library_dir=user_library_dir)
    bricks = reg.get("bricks", [])
    atoms = [b for b in bricks if b.get("kind") != "composite"]
    composites = [b for b in bricks if b.get("kind") == "composite"]

    theme = resolve_theme(theme_name)
    font = theme.get("font_family", "Arial, Helvetica, sans-serif")

    cell_w, cell_h = 228.0, 174.0
    gap = 18.0
    pad = 24.0
    header_h = 56.0
    sec_h = 38.0

    atom_rows = max(1, math.ceil(len(atoms) / cols))
    comp_rows = math.ceil(len(composites) / cols) if composites else 0

    total_w = pad * 2 + cols * cell_w + (cols - 1) * gap
    total_h = (
        pad * 2
        + header_h
        + sec_h
        + atom_rows * cell_h
        + max(0, atom_rows - 1) * gap
    )
    if composites:
        total_h += 24.0 + sec_h + comp_rows * cell_h + max(0, comp_rows - 1) * gap

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w:.0f}" height="{total_h:.0f}" viewBox="0 0 {total_w:.0f} {total_h:.0f}">',
        f'  <rect x="0" y="0" width="{total_w:.0f}" height="{total_h:.0f}" fill="#F8FAFC"/>',
        f'  <text x="{pad:.0f}" y="{pad + 18:.0f}" font-family="{font}" font-size="20" font-weight="700" fill="{theme["text"]}">FigBricks Component Catalog (2-Tier Atomic Architecture)</text>',
        f'  <text x="{pad:.0f}" y="{pad + 38:.0f}" font-family="{font}" font-size="12" fill="{theme["muted"]}">Theme: {esc(theme_name)} · {len(atoms)} Atomic Primitives + {len(composites)} Reusable Composite Recipes</text>',
    ]

    global_idx = 0

    def _draw_section(title: str, subtitle: str, items: list[dict], start_y: float) -> float:
        nonlocal global_idx
        parts.append(
            f'  <text x="{pad:.0f}" y="{start_y + 14:.0f}" font-family="{font}" font-size="14" font-weight="700" fill="{theme["primary"]}">{esc(title)}</text>'
        )
        parts.append(
            f'  <text x="{pad:.0f}" y="{start_y + 30:.0f}" font-family="{font}" font-size="10.5" fill="{theme["muted"]}">{esc(subtitle)}</text>'
        )
        grid_y = start_y + sec_h
        for i, entry in enumerate(items):
            global_idx += 1
            r = i // cols
            c = i % cols
            cx = pad + c * (cell_w + gap)
            cy = grid_y + r * (cell_h + gap)
            bid = entry["id"]
            kind = entry["kind"]

            border_col = "#CBD5E1" if kind == "composite" else "#E2E8F0"
            dash_attr = ' stroke-dasharray="5 3"' if kind == "composite" else ""
            parts.append(
                f'  <rect x="{cx:.1f}" y="{cy:.1f}" width="{cell_w:.1f}" height="{cell_h:.1f}" '
                f'rx="10" fill="#FFFFFF" stroke="{border_col}" stroke-width="1.2"{dash_attr}/>'
            )

            if kind == "composite":
                badge_col, badge_bg = theme["secondary"], theme["secondary_light"]
            elif kind == "parametric":
                badge_col, badge_bg = theme["primary"], theme["primary_light"]
            else:
                badge_col, badge_bg = theme["accent"], theme["accent_light"]

            parts.append(
                f'  <rect x="{cx + cell_w - 78:.1f}" y="{cy + 8:.1f}" width="68" height="16" rx="8" fill="{badge_bg}"/>'
            )
            parts.append(
                f'  <text x="{cx + cell_w - 44:.1f}" y="{cy + 16:.1f}" text-anchor="middle" dy="0.35em" '
                f'font-family="{font}" font-size="8.5" font-weight="700" fill="{badge_col}">{esc(kind)}</text>'
            )

            standalone, bw, bh, _, _ = instantiate_brick(
                bid, library_dir=library_dir, user_library_dir=user_library_dir, theme=theme
            )
            isolated = namespace_svg_ids(standalone, f"cat_{global_idx:02d}_")
            inner, vb = strip_svg_wrapper(isolated)
            vb_str = f"{vb[0]:g} {vb[1]:g} {vb[2]:g} {vb[3]:g}"

            max_pw, max_ph = cell_w - 28.0, 94.0
            scale = min(max_pw / max(1.0, bw), max_ph / max(1.0, bh), 1.0)
            rw, rh = bw * scale, bh * scale
            rx = cx + (cell_w - rw) / 2.0
            ry = cy + 28.0 + (max_ph - rh) / 2.0

            parts.append(
                f'  <svg x="{rx:.1f}" y="{ry:.1f}" width="{rw:.1f}" height="{rh:.1f}" viewBox="{vb_str}">\n{inner}\n  </svg>'
            )
            parts.append(
                f'  <text x="{cx + cell_w/2:.1f}" y="{cy + cell_h - 28:.1f}" text-anchor="middle" dy="0.35em" '
                f'font-family="{font}" font-size="11.5" font-weight="700" fill="{theme["text"]}">{esc(bid)}</text>'
            )
            if kind == "composite" and entry.get("usesAtoms"):
                sub_txt = "uses: " + " + ".join(entry["usesAtoms"][:3])
            else:
                sub_txt = f"{entry['category']} · {entry['defaultSize']['w']:g}×{entry['defaultSize']['h']:g}"
            parts.append(
                f'  <text x="{cx + cell_w/2:.1f}" y="{cy + cell_h - 12:.1f}" text-anchor="middle" dy="0.35em" '
                f'font-family="{font}" font-size="9.0" fill="{theme["muted"]}">{esc(sub_txt)}</text>'
            )
        rows_used = max(1, math.ceil(len(items) / cols))
        return grid_y + rows_used * cell_h + max(0, rows_used - 1) * gap

    y_after_atoms = _draw_section(
        f"Layer 1: Atomic Primitives ({len(atoms)} Atoms)",
        "Indivisible minimal SVG building blocks (static icons/operators + parametric geometric atoms)",
        atoms,
        pad + header_h,
    )
    if composites:
        _draw_section(
            f"Layer 2: Composite Recipes / Assembly References ({len(composites)} Composites)",
            "Reusable combinations built strictly from Layer 1 Atoms — auto-expand into editable atoms on assembly",
            composites,
            y_after_atoms + 24.0,
        )

    parts.append("</svg>")
    return "\n".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render a 2-tier visual contact-sheet catalog of FigBricks.")
    parser.add_argument("--library", help="Optional override built-in library directory")
    parser.add_argument("--user-library", help="Optional override user overlay library directory")
    parser.add_argument("--theme", default="cvpr_blue", help="Theme preset name")
    parser.add_argument("--cols", type=int, default=4, help="Columns per row")
    parser.add_argument("--out-svg", help="Optional output catalog SVG path")
    parser.add_argument("--out-png", help="Optional output catalog PNG path")
    parser.add_argument("--out-md", help="Optional output Markdown handbook path (e.g. CATALOG.md)")
    parser.add_argument("--scale", type=float, default=2.0, help="PNG render scale")
    args = parser.parse_args()

    library_dir, user_library_dir = resolve_library_layers(args.library, args.user_library)
    if args.out_svg or args.out_png:
        svg_text = build_catalog_svg(
            library_dir, user_library_dir=user_library_dir, theme_name=args.theme, cols=args.cols
        )
        if args.out_svg:
            out_svg = Path(args.out_svg)
            out_svg.parent.mkdir(parents=True, exist_ok=True)
            out_svg.write_text(svg_text, encoding="utf-8")
            print(f"Wrote catalog SVG: {out_svg}")
        if args.out_png:
            out_png = render_svg_to_png(svg_text, Path(args.out_png), scale=args.scale, background="#F8FAFC")
            print(f"Wrote catalog PNG: {out_png}")
    if args.out_md:
        md_text = build_catalog_markdown(library_dir, user_library_dir=user_library_dir)
        out_md = Path(args.out_md)
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(md_text, encoding="utf-8")
        print(f"Wrote catalog Markdown: {out_md}")
    if not (args.out_svg or args.out_png or args.out_md):
        parser.error("Provide at least one of --out-svg, --out-png, or --out-md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
