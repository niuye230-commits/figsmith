#!/usr/bin/env python3
"""Generate a zero-backend, self-contained interactive HTML brick browser (`docs/index.html`).

Works identically when opened locally via `file://` or hosted on GitHub Pages.
Pre-renders every registered brick (Atoms + Composites) across all 5 academic
theme presets so users can:
- Visually search and filter by tier, category, and keywords
- Switch color themes instantaneously in the browser
- Toggle anchor port dots for diagram wiring reference
- One-click Copy SVG (paste into Figma/Illustrator), Download .svg (drop into
  PowerPoint/Keynote), or Copy AI Prompt Snippet (paste into ChatGPT/Claude/Gemini)
- Drag & drop their own custom .svg files to preview and export ready-to-add
  brick files + 1-line CLI import commands
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common import (
    load_brick_meta,
    load_registry,
    namespace_svg_ids,
    resolve_library_dir,
    resolve_theme,
)
from render_brick import instantiate_brick

CATEGORY_META = {
    "tensor": ("Tensors & 3D", "张量 / 3D 特征"),
    "backbone": ("Backbone & Blocks", "网络主干 / 模块框"),
    "attention": ("Attention", "注意力交互"),
    "sequence": ("Matrices & Grids", "矩阵 / 序列网格"),
    "operator": ("Operators & Flow", "算子 / 箭头 / 括号"),
    "badge": ("Badges & Scales", "徽章 / Loss / 色条"),
    "icon": ("Icons & Nodes", "语义图标 / 节点"),
    "container": ("Containers", "容器框"),
    "data_slot": ("Data & Curves", "图像 / 曲线槽"),
    "science_device": ("Sensors & Devices", "传感器 / 设备"),
    "recipe": ("Composite Recipes", "组合配方"),
    "custom": ("Custom Assets", "自定义素材"),
}


def build_gallery_payload(library_dir: Path) -> dict[str, Any]:
    presets = json.loads((SKILL_ROOT / "themes" / "presets.json").read_text(encoding="utf-8"))
    reg = load_registry(library_dir)
    bricks_out: list[dict[str, Any]] = []

    for entry in reg.get("bricks", []):
        bid = entry["id"]
        meta = load_brick_meta(bid, library_dir)
        svgs_by_theme: dict[str, str] = {}
        final_w = float(meta["defaultSize"]["w"])
        final_h = float(meta["defaultSize"]["h"])
        ports = dict(meta.get("ports") or {})

        for theme_key in presets.keys():
            theme = resolve_theme(theme_key)
            svg_text, w, h, p_out, _ = instantiate_brick(bid, library_dir=library_dir, theme=theme)
            final_w, final_h = w, h
            ports = p_out
            # Namespace internal IDs per (brick, theme) so inline SVGs never collide on the page
            svgs_by_theme[theme_key] = namespace_svg_ids(svg_text, f"g_{bid}_{theme_key}")

        bricks_out.append(
            {
                "id": bid,
                "name": meta["name"],
                "kind": meta["kind"],
                "tier": meta.get("tier") or ("composite" if meta["kind"] == "composite" else "atom"),
                "category": meta.get("category", "custom"),
                "domains": meta.get("domains", []),
                "tags": meta.get("tags", []),
                "description": meta.get("description", ""),
                "defaultSize": {"w": round(final_w, 1), "h": round(final_h, 1)},
                "ports": ports,
                "paramsSchema": meta.get("paramsSchema") or {},
                "usesAtoms": entry.get("usesAtoms", []),
                "svgs": svgs_by_theme,
            }
        )

    theme_meta = {
        k: {
            "name": v["name"],
            "primary": v["primary"],
            "accent": v["accent"],
            "surface": v["surface"],
        }
        for k, v in presets.items()
    }

    return {
        "version": "0.1.0",
        "total": len(bricks_out),
        "atomCount": sum(1 for b in bricks_out if b["tier"] != "composite"),
        "compositeCount": sum(1 for b in bricks_out if b["tier"] == "composite"),
        "themes": theme_meta,
        "categories": CATEGORY_META,
        "bricks": bricks_out,
    }


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>FigBricks — Reusable Scientific SVG Module Library</title>
  <style>
    :root {
      --bg: #f8fafc;
      --card: #ffffff;
      --ink: #0f172a;
      --muted: #64748b;
      --border: #e2e8f0;
      --primary: #2563eb;
      --primary-soft: #eff6ff;
      --accent: #d97706;
      --radius: 14px;
      --shadow: 0 1px 3px rgba(15, 23, 42, 0.06), 0 4px 16px rgba(15, 23, 42, 0.04);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.5;
    }
    header {
      background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 60%, #1e40af 100%);
      color: #ffffff;
      padding: 28px 24px 24px;
      border-bottom: 1px solid rgba(255,255,255,0.12);
    }
    .wrap { max-width: 1380px; margin: 0 auto; }
    .hero-top {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }
    .brand h1 {
      margin: 0;
      font-size: 26px;
      letter-spacing: -0.02em;
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .brand-badge {
      font-size: 12px;
      font-weight: 600;
      background: rgba(255,255,255,0.16);
      padding: 3px 10px;
      border-radius: 999px;
      letter-spacing: 0.02em;
    }
    .brand p {
      margin: 6px 0 0;
      color: #cbd5e1;
      font-size: 14px;
      max-width: 720px;
    }
    .hero-actions {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
    }
    .btn {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 8px 14px;
      border-radius: 9px;
      border: 1px solid var(--border);
      background: #ffffff;
      color: var(--ink);
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      text-decoration: none;
      transition: all 0.14s ease;
    }
    .btn:hover { background: #f1f5f9; transform: translateY(-1px); }
    .btn-primary {
      background: #2563eb;
      border-color: #2563eb;
      color: #ffffff;
    }
    .btn-primary:hover { background: #1d4ed8; }
    .btn-ghost {
      background: rgba(255,255,255,0.12);
      border-color: rgba(255,255,255,0.28);
      color: #ffffff;
    }
    .btn-ghost:hover { background: rgba(255,255,255,0.22); }
    .btn-sm {
      padding: 5px 10px;
      font-size: 12px;
      border-radius: 7px;
    }

    .toolbar {
      position: sticky;
      top: 0;
      z-index: 20;
      background: rgba(248, 250, 252, 0.94);
      backdrop-filter: blur(10px);
      border-bottom: 1px solid var(--border);
      padding: 14px 24px;
    }
    .toolbar-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 12px;
    }
    .search-box {
      flex: 1 1 260px;
      position: relative;
    }
    .search-box input {
      width: 100%;
      padding: 9px 14px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: #ffffff;
      font-size: 14px;
      color: var(--ink);
      outline: none;
    }
    .search-box input:focus {
      border-color: var(--primary);
      box-shadow: 0 0 0 3px rgba(37,99,235,0.12);
    }
    .pill-group {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      align-items: center;
    }
    .pill {
      padding: 6px 12px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: #ffffff;
      color: #334155;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.12s;
    }
    .pill:hover { border-color: #94a3b8; }
    .pill.active {
      background: var(--ink);
      border-color: var(--ink);
      color: #ffffff;
    }
    .theme-btn {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 5px 10px;
      border-radius: 999px;
      border: 1.5px solid var(--border);
      background: #ffffff;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      color: #334155;
    }
    .theme-btn.active {
      border-color: #2563eb;
      background: #eff6ff;
      color: #1d4ed8;
    }
    .swatch {
      width: 12px;
      height: 12px;
      border-radius: 50%;
      display: inline-block;
      border: 1px solid rgba(0,0,0,0.15);
    }
    .cats-row {
      margin-top: 10px;
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      align-items: center;
    }
    .toggle-label {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 12.5px;
      font-weight: 600;
      color: #334155;
      cursor: pointer;
      padding: 5px 10px;
      border-radius: 8px;
      background: #ffffff;
      border: 1px solid var(--border);
    }

    main { padding: 22px 24px 60px; }
    .stats-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      color: var(--muted);
      font-size: 13px;
      flex-wrap: wrap;
      gap: 8px;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
      gap: 18px;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      display: flex;
      flex-direction: column;
      overflow: hidden;
      transition: transform 0.14s ease, box-shadow 0.14s ease, border-color 0.14s ease;
    }
    .card:hover {
      transform: translateY(-2px);
      border-color: #cbd5e1;
      box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
    }
    .preview-stage {
      height: 175px;
      background:
        radial-gradient(#e2e8f0 1px, transparent 1px) 0 0 / 16px 16px,
        #ffffff;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 16px;
      position: relative;
      border-bottom: 1px solid #f1f5f9;
      cursor: pointer;
    }
    .preview-inner {
      position: relative;
      display: flex;
      align-items: center;
      justify-content: center;
      max-width: 100%;
      max-height: 100%;
    }
    .preview-stage svg {
      max-width: 240px;
      max-height: 140px;
      width: auto;
      height: auto;
      display: block;
    }
    .tier-tag {
      position: absolute;
      top: 10px;
      left: 10px;
      font-size: 10.5px;
      font-weight: 700;
      text-transform: uppercase;
      padding: 2px 8px;
      border-radius: 999px;
      letter-spacing: 0.04em;
    }
    .tier-atom { background: #eff6ff; color: #1d4ed8; border: 1px solid #bfdbfe; }
    .tier-composite { background: #fef3c7; color: #b45309; border: 1px solid #fde68a; }
    .tier-local { background: #dcfce7; color: #15803d; border: 1px solid #bbf7d0; }
    .kind-tag {
      position: absolute;
      top: 10px;
      right: 10px;
      font-size: 10.5px;
      font-weight: 600;
      color: #64748b;
      background: rgba(255,255,255,0.92);
      border: 1px solid var(--border);
      padding: 2px 7px;
      border-radius: 6px;
    }
    .card-body {
      padding: 14px 16px 12px;
      flex: 1;
      display: flex;
      flex-direction: column;
    }
    .card-id {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 13.5px;
      font-weight: 700;
      color: var(--ink);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
    }
    .card-size {
      font-size: 11px;
      font-weight: 500;
      color: var(--muted);
    }
    .card-name {
      font-size: 12.5px;
      font-weight: 600;
      color: #334155;
      margin-top: 3px;
    }
    .card-desc {
      font-size: 12px;
      color: var(--muted);
      margin: 6px 0 10px;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }
    .card-tags {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      margin-top: auto;
      margin-bottom: 12px;
    }
    .tag {
      font-size: 10.5px;
      padding: 2px 7px;
      border-radius: 5px;
      background: #f1f5f9;
      color: #475569;
    }
    .card-actions {
      display: grid;
      grid-template-columns: 1fr 1fr 1fr;
      gap: 6px;
      padding-top: 10px;
      border-top: 1px solid #f1f5f9;
    }
    .card-actions .btn-sm {
      justify-content: center;
      padding: 6px 6px;
    }

    /* Modals */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(15, 23, 42, 0.55);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 20px;
      z-index: 100;
    }
    .modal-backdrop.open { display: flex; }
    .modal {
      background: #ffffff;
      border-radius: 16px;
      max-width: 820px;
      width: 100%;
      max-height: 90vh;
      overflow-y: auto;
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.25);
      padding: 24px;
    }
    .modal-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
      margin-bottom: 16px;
    }
    .modal-header h2 { margin: 0; font-size: 20px; }
    .modal-preview {
      background: radial-gradient(#e2e8f0 1px, transparent 1px) 0 0 / 16px 16px, #ffffff;
      border: 1px solid var(--border);
      border-radius: 12px;
      min-height: 220px;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 24px;
      margin-bottom: 16px;
    }
    .modal-preview svg {
      max-width: 100%;
      max-height: 280px;
      width: auto;
      height: auto;
    }
    .code-block {
      background: #0f172a;
      color: #e2e8f0;
      border-radius: 10px;
      padding: 12px 14px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 12px;
      overflow-x: auto;
      white-space: pre-wrap;
      word-break: break-all;
      margin: 8px 0 14px;
    }
    .section-lbl {
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
      margin: 14px 0 6px;
    }
    .drop-zone {
      border: 2px dashed #94a3b8;
      border-radius: 12px;
      padding: 28px;
      text-align: center;
      background: #f8fafc;
      cursor: pointer;
      transition: all 0.15s;
    }
    .drop-zone.dragover {
      border-color: #2563eb;
      background: #eff6ff;
    }
    .form-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
      margin-top: 14px;
    }
    .form-field label {
      display: block;
      font-size: 12px;
      font-weight: 600;
      margin-bottom: 4px;
      color: #334155;
    }
    .form-field input, .form-field select {
      width: 100%;
      padding: 8px 10px;
      border-radius: 8px;
      border: 1px solid var(--border);
      font-size: 13px;
    }
    .toast {
      position: fixed;
      bottom: 24px;
      right: 24px;
      background: #0f172a;
      color: #ffffff;
      padding: 10px 16px;
      border-radius: 10px;
      font-size: 13px;
      font-weight: 600;
      box-shadow: 0 10px 25px rgba(0,0,0,0.2);
      opacity: 0;
      transform: translateY(10px);
      pointer-events: none;
      transition: all 0.2s ease;
      z-index: 200;
    }
    .toast.show { opacity: 1; transform: translateY(0); }
    @media (max-width: 640px) {
      .form-grid { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <header>
    <div class="wrap hero-top">
      <div class="brand">
        <h1>
          FigBricks Gallery
          <span class="brand-badge" id="countBadge">Loading...</span>
        </h1>
        <p>
          Reusable, themeable scientific SVG building blocks for papers.
          Copy directly into <strong>Figma / Illustrator</strong>, download <code>.svg</code> for <strong>PowerPoint / Keynote</strong>,
          or copy structured prompts for <strong>ChatGPT / Claude / Gemini / FigSmith</strong>.
        </p>
      </div>
      <div class="hero-actions">
        <button class="btn btn-primary" id="openAddModalBtn">+ Add Your SVG Brick</button>
        <a class="btn btn-ghost" href="https://github.com/niuye230-commits/figsmith" target="_blank" rel="noopener">GitHub Repo</a>
      </div>
    </div>
  </header>

  <section class="toolbar">
    <div class="wrap">
      <div class="toolbar-row">
        <div class="search-box">
          <input id="searchInput" type="search" placeholder="Search bricks (e.g. tensor, lora, attention, bev, frozen, arrow, matrix)..." />
        </div>
        <div class="pill-group" id="tierPills">
          <button class="pill active" data-tier="all">All</button>
          <button class="pill" data-tier="atom">Layer 1: Atoms</button>
          <button class="pill" data-tier="composite">Layer 2: Composites</button>
        </div>
        <label class="toggle-label" title="Overlay normalized anchor port dots on previews">
          <input type="checkbox" id="portsToggle" />
          Show Ports
        </label>
        <div class="pill-group" id="themeBar"></div>
      </div>
      <div class="cats-row" id="categoryPills"></div>
    </div>
  </section>

  <main class="wrap">
    <div class="stats-bar">
      <span id="resultStats"></span>
      <span>Tip: Click any brick card to inspect ports, parameters, CLI customization command, or raw SVG.</span>
    </div>
    <div class="grid" id="brickGrid"></div>
  </main>

  <!-- Detail Modal -->
  <div class="modal-backdrop" id="detailModal">
    <div class="modal">
      <div class="modal-header">
        <div>
          <h2 id="modalTitle"></h2>
          <div id="modalSubtitle" style="color:#64748b;font-size:13px;margin-top:2px;"></div>
        </div>
        <button class="btn btn-sm" id="closeDetailBtn">Close</button>
      </div>
      <div class="modal-preview" id="modalPreview"></div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px;">
        <button class="btn btn-primary btn-sm" id="modalCopySvg">Copy SVG (Figma / Illustrator)</button>
        <button class="btn btn-sm" id="modalDownloadSvg">Download .svg (PPT / Keynote)</button>
        <button class="btn btn-sm" id="modalCopyAi">Copy Prompt + SVG for Other AI</button>
      </div>
      <div class="section-lbl">Description & Anchor Ports</div>
      <div id="modalMeta" style="font-size:13px;color:#334155;"></div>
      <div class="section-lbl">Customize via CLI (Resize / Change Layers / Retheme)</div>
      <div class="code-block" id="modalCli"></div>
      <div class="section-lbl">Standalone SVG Source</div>
      <div class="code-block" id="modalSvgCode" style="max-height:180px;"></div>
    </div>
  </div>

  <!-- Add Custom Brick Modal -->
  <div class="modal-backdrop" id="addModal">
    <div class="modal">
      <div class="modal-header">
        <div>
          <h2>Add Your Own SVG Module (添加自定义素材)</h2>
          <div style="color:#64748b;font-size:13px;margin-top:2px;">
            Preview a local <code>.svg</code> right here, download its <code>.meta.json</code>, or copy the 1-line CLI command to register it into your permanent library.
          </div>
        </div>
        <button class="btn btn-sm" id="closeAddBtn">Close</button>
      </div>
      <div class="drop-zone" id="dropZone">
        <input type="file" id="fileInput" accept=".svg,image/svg+xml" style="display:none;" />
        <strong>Drop an <code>.svg</code> file here</strong> or click to browse from your computer
        <div style="font-size:12px;color:#64748b;margin-top:4px;">Supports vector icons from Illustrator, Figma, PowerPoint, Inkscape, IconPark, Tabler, etc.</div>
      </div>
      <div id="customPreviewWrap" style="display:none;margin-top:14px;">
        <div class="modal-preview" id="customPreviewStage" style="min-height:140px;"></div>
        <div class="form-grid">
          <div class="form-field">
            <label>Brick ID (snake_case)</label>
            <input id="customId" type="text" placeholder="e.g. lidar_sensor" />
          </div>
          <div class="form-field">
            <label>Display Name</label>
            <input id="customName" type="text" placeholder="e.g. LiDAR Sensor Icon" />
          </div>
          <div class="form-field">
            <label>Category</label>
            <select id="customCategory">
              <option value="icon">icon (Icons &amp; Nodes)</option>
              <option value="tensor">tensor (Tensors &amp; 3D)</option>
              <option value="backbone">backbone (Blocks)</option>
              <option value="operator">operator (Operators &amp; Flow)</option>
              <option value="badge">badge (Badges &amp; Scales)</option>
              <option value="science_device">science_device (Sensors &amp; Devices)</option>
              <option value="custom">custom</option>
            </select>
          </div>
          <div class="form-field">
            <label>Tags (comma-separated)</label>
            <input id="customTags" type="text" placeholder="e.g. lidar,3d,autonomous" />
          </div>
        </div>
        <div class="section-lbl">1-Line CLI Command to Permanently Add &amp; Rebuild Gallery</div>
        <div class="code-block" id="customCliCmd"></div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <button class="btn btn-primary btn-sm" id="addToSessionBtn">Add to Browser Preview</button>
          <button class="btn btn-sm" id="copyCustomCliBtn">Copy CLI Command</button>
          <button class="btn btn-sm" id="downloadCustomMetaBtn">Download .meta.json</button>
        </div>
      </div>
    </div>
  </div>

  <div class="toast" id="toast"></div>

  <script>
    const DATA = __FIGBRICKS_DATA__;
    const STATE = {
      theme: "cvpr_blue",
      tier: "all",
      category: "all",
      query: "",
      showPorts: false,
      customBricks: [],
      activeBrick: null,
      uploadedSvg: "",
      uploadedFile: ""
    };

    const $ = id => document.getElementById(id);

    function showToast(msg) {
      const t = $("toast");
      t.textContent = msg;
      t.classList.add("show");
      clearTimeout(t._timer);
      t._timer = setTimeout(() => t.classList.remove("show"), 2000);
    }

    function allBricks() {
      return [...STATE.customBricks, ...DATA.bricks];
    }

    function getBrickSvg(brick, themeKey) {
      return (brick.svgs && brick.svgs[themeKey]) || Object.values(brick.svgs)[0] || "";
    }

    function withPortOverlay(svgStr, brick) {
      if (!STATE.showPorts || !brick.ports) return svgStr;
      const vbMatch = svgStr.match(/viewBox="([^"]+)"/);
      if (!vbMatch) return svgStr;
      const parts = vbMatch[1].trim().split(/[\s,]+/).map(Number);
      if (parts.length !== 4) return svgStr;
      const [vx, vy, vw, vh] = parts;
      const r = Math.max(2.4, Math.min(vw, vh) * 0.032);
      const dots = Object.entries(brick.ports).map(([pname, uv]) => {
        const cx = (vx + uv[0] * vw).toFixed(1);
        const cy = (vy + uv[1] * vh).toFixed(1);
        return `<circle cx="${cx}" cy="${cy}" r="${r.toFixed(1)}" fill="#ef4444" stroke="#ffffff" stroke-width="1"><title>${pname} [${uv[0]}, ${uv[1]}]</title></circle>`;
      }).join("");
      return svgStr.replace(/<\/svg>\s*$/i, `<g class="port-overlay">${dots}</g></svg>`);
    }

    function buildAiPrompt(brick) {
      const svg = getBrickSvg(brick, STATE.theme);
      return [
        `# FigBricks Reusable Module: ${brick.id}`,
        `- Name: ${brick.name}`,
        `- Tier/Kind: ${brick.tier} (${brick.kind}) | Category: ${brick.category}`,
        `- Default Size: ${brick.defaultSize.w} x ${brick.defaultSize.h}`,
        `- Theme: ${STATE.theme}`,
        `- Named Anchor Ports (normalized [u, v]): ${JSON.stringify(brick.ports)}`,
        `- Description: ${brick.description}`,
        ``,
        `Use this clean SVG module directly in our scientific figure (preserve vector sharpness and align connectors to its anchor ports):`,
        "```svg",
        svg,
        "```"
      ].join("\n");
    }

    function downloadText(filename, content, mime) {
      const blob = new Blob([content], { type: mime });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    }

    async function copyText(text, label) {
      try {
        await navigator.clipboard.writeText(text);
        showToast(label);
      } catch (_) {
        const ta = document.createElement("textarea");
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        ta.remove();
        showToast(label);
      }
    }

    function initControls() {
      const total = allBricks().length;
      $("countBadge").textContent = `${DATA.atomCount} Atoms · ${DATA.compositeCount} Composites`;

      // Theme buttons
      const tb = $("themeBar");
      tb.innerHTML = "";
      for (const [k, meta] of Object.entries(DATA.themes)) {
        const btn = document.createElement("button");
        btn.className = "theme-btn" + (STATE.theme === k ? " active" : "");
        btn.innerHTML = `<span class="swatch" style="background:${meta.primary}"></span><span class="swatch" style="background:${meta.accent}"></span>${k}`;
        btn.onclick = () => {
          STATE.theme = k;
          document.querySelectorAll(".theme-btn").forEach(b => b.classList.remove("active"));
          btn.classList.add("active");
          renderGrid();
          if (STATE.activeBrick && $("detailModal").classList.contains("open")) {
            openDetail(STATE.activeBrick);
          }
        };
        tb.appendChild(btn);
      }

      // Category pills
      const cp = $("categoryPills");
      cp.innerHTML = "";
      const cats = ["all", ...new Set(allBricks().map(b => b.category))];
      for (const c of cats) {
        const btn = document.createElement("button");
        btn.className = "pill" + (STATE.category === c ? " active" : "");
        const label = c === "all" ? "All Categories" : ((DATA.categories[c] && DATA.categories[c][0]) || c);
        btn.textContent = label;
        btn.onclick = () => {
          STATE.category = c;
          cp.querySelectorAll(".pill").forEach(p => p.classList.remove("active"));
          btn.classList.add("active");
          renderGrid();
        };
        cp.appendChild(btn);
      }

      // Tier pills
      $("tierPills").querySelectorAll(".pill").forEach(btn => {
        btn.onclick = () => {
          STATE.tier = btn.dataset.tier;
          $("tierPills").querySelectorAll(".pill").forEach(p => p.classList.remove("active"));
          btn.classList.add("active");
          renderGrid();
        };
      });

      $("searchInput").addEventListener("input", e => {
        STATE.query = e.target.value.trim().toLowerCase();
        renderGrid();
      });

      $("portsToggle").addEventListener("change", e => {
        STATE.showPorts = e.target.checked;
        renderGrid();
        if (STATE.activeBrick && $("detailModal").classList.contains("open")) {
          openDetail(STATE.activeBrick);
        }
      });
    }

    function filterBricks() {
      return allBricks().filter(b => {
        if (STATE.tier !== "all" && b.tier !== STATE.tier) return false;
        if (STATE.category !== "all" && b.category !== STATE.category) return false;
        if (STATE.query) {
          const hay = [b.id, b.name, b.description, b.category, ...(b.tags || []), ...(b.usesAtoms || [])].join(" ").toLowerCase();
          return STATE.query.split(/\s+/).every(tok => hay.includes(tok));
        }
        return true;
      });
    }

    function renderGrid() {
      const items = filterBricks();
      $("resultStats").textContent = `Showing ${items.length} of ${allBricks().length} bricks · Active theme: ${STATE.theme}`;
      const grid = $("brickGrid");
      grid.innerHTML = "";

      if (!items.length) {
        grid.innerHTML = `<div style="grid-column:1/-1;text-align:center;padding:48px;color:#64748b;">No matching bricks. Try another keyword or switch category to All.</div>`;
        return;
      }

      for (const b of items) {
        const card = document.createElement("article");
        card.className = "card";
        const tierClass = b._local ? "tier-local" : (b.tier === "composite" ? "tier-composite" : "tier-atom");
        const tierLbl = b._local ? "Local Preview" : (b.tier === "composite" ? "Composite" : "Atom");
        const svgMarkup = withPortOverlay(getBrickSvg(b, STATE.theme), b);
        const tagHtml = (b.tags || []).slice(0, 4).map(t => `<span class="tag">${t}</span>`).join("");

        card.innerHTML = `
          <div class="preview-stage">
            <span class="tier-tag ${tierClass}">${tierLbl}</span>
            <span class="kind-tag">${b.kind}</span>
            <div class="preview-inner">${svgMarkup}</div>
          </div>
          <div class="card-body">
            <div class="card-id">
              <span>${b.id}</span>
              <span class="card-size">${b.defaultSize.w}×${b.defaultSize.h}</span>
            </div>
            <div class="card-name">${b.name}</div>
            <div class="card-desc">${b.description}</div>
            <div class="card-tags">${tagHtml}</div>
            <div class="card-actions">
              <button class="btn btn-sm" data-act="copy-svg" title="Copy standalone SVG for Figma / Illustrator">Copy SVG</button>
              <button class="btn btn-sm" data-act="dl-svg" title="Download .svg for PowerPoint / Keynote">↓ .svg</button>
              <button class="btn btn-sm" data-act="copy-ai" title="Copy structured prompt + SVG for ChatGPT / Claude / Gemini">For AI</button>
            </div>
          </div>
        `;

        card.querySelector(".preview-stage").onclick = () => openDetail(b);
        card.querySelector('[data-act="copy-svg"]').onclick = e => {
          e.stopPropagation();
          copyText(getBrickSvg(b, STATE.theme), `Copied ${b.id} SVG (${STATE.theme})!`);
        };
        card.querySelector('[data-act="dl-svg"]').onclick = e => {
          e.stopPropagation();
          downloadText(`${b.id}_${STATE.theme}.svg`, getBrickSvg(b, STATE.theme), "image/svg+xml");
          showToast(`Downloaded ${b.id}_${STATE.theme}.svg`);
        };
        card.querySelector('[data-act="copy-ai"]').onclick = e => {
          e.stopPropagation();
          copyText(buildAiPrompt(b), `Copied AI prompt + SVG for ${b.id}!`);
        };
        grid.appendChild(card);
      }
    }

    function openDetail(b) {
      STATE.activeBrick = b;
      const svg = getBrickSvg(b, STATE.theme);
      $("modalTitle").textContent = `${b.id} — ${b.name}`;
      $("modalSubtitle").textContent = `${b.tier.toUpperCase()} · ${b.kind} · ${b.category} · Default ${b.defaultSize.w}×${b.defaultSize.h} · Theme: ${STATE.theme}`;
      $("modalPreview").innerHTML = withPortOverlay(svg, b);

      const portsStr = Object.entries(b.ports || {}).map(([k, v]) => `<code>${k}: [${v[0]}, ${v[1]}]</code>`).join(" · ");
      const atomsStr = (b.usesAtoms && b.usesAtoms.length)
        ? `<div style="margin-top:6px;"><strong>Reuses Atoms:</strong> ${b.usesAtoms.map(a => `<code>${a}</code>`).join(" + ")}</div>`
        : "";
      const paramsKeys = Object.keys(b.paramsSchema || {});
      const paramsStr = paramsKeys.length
        ? `<div style="margin-top:6px;"><strong>Customizable Params:</strong> ${paramsKeys.map(k => `<code>${k}</code>`).join(", ")}</div>`
        : "";

      $("modalMeta").innerHTML = `
        <div>${b.description}</div>
        <div style="margin-top:8px;"><strong>Ports:</strong> ${portsStr}</div>
        ${atomsStr}${paramsStr}
      `;
      $("modalCli").textContent =
        `python3 skills/figbricks/scripts/render_brick.py ${b.id} \\\n` +
        `  --theme ${STATE.theme} \\\n` +
        `  --out-svg local-outputs/${b.id}.svg`;
      $("modalSvgCode").textContent = svg;

      $("modalCopySvg").onclick = () => copyText(svg, `Copied ${b.id} SVG!`);
      $("modalDownloadSvg").onclick = () => downloadText(`${b.id}_${STATE.theme}.svg`, svg, "image/svg+xml");
      $("modalCopyAi").onclick = () => copyText(buildAiPrompt(b), `Copied AI prompt + SVG for ${b.id}!`);
      $("detailModal").classList.add("open");
    }

    // Custom SVG upload / import helper
    function updateCustomCli() {
      const id = ($("customId").value || "my_brick").trim();
      const name = ($("customName").value || id).trim();
      const cat = $("customCategory").value;
      const tags = ($("customTags").value || cat).trim();
      const fname = STATE.uploadedFile || `${id}.svg`;
      $("customCliCmd").textContent =
        `python3 skills/figbricks/scripts/add_svg_brick.py "${fname}" \\\n` +
        `  --id ${id} --name "${name}" --category ${cat} --tags "${tags}" \\\n` +
        `  --auto-tokenize --rebuild-gallery`;
    }

    function handleSvgFile(file) {
      if (!file) return;
      STATE.uploadedFile = file.name;
      const reader = new FileReader();
      reader.onload = () => {
        const text = String(reader.result || "");
        if (!text.includes("<svg")) {
          showToast("Please choose a valid .svg file");
          return;
        }
        STATE.uploadedSvg = text;
        const baseId = file.name.replace(/\.svg$/i, "").toLowerCase().replace(/[^a-z0-9_]+/g, "_").replace(/^_+|_+$/g, "") || "custom_brick";
        $("customId").value = baseId;
        $("customName").value = baseId.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase());
        $("customTags").value = `${$("customCategory").value},custom`;
        $("customPreviewStage").innerHTML = text;
        $("customPreviewWrap").style.display = "block";
        updateCustomCli();
      };
      reader.readAsText(file);
    }

    function closeDetail() {
      $("detailModal").classList.remove("open");
      STATE.activeBrick = null;
    }

    $("openAddModalBtn").onclick = () => $("addModal").classList.add("open");
    $("closeAddBtn").onclick = () => $("addModal").classList.remove("open");
    $("closeDetailBtn").onclick = closeDetail;
    $("detailModal").onclick = e => { if (e.target === $("detailModal")) closeDetail(); };
    $("addModal").onclick = e => { if (e.target === $("addModal")) $("addModal").classList.remove("open"); };
    document.addEventListener("keydown", e => {
      if (e.key === "Escape") {
        closeDetail();
        $("addModal").classList.remove("open");
      }
    });

    const dz = $("dropZone");
    dz.onclick = () => $("fileInput").click();
    $("fileInput").onchange = e => handleSvgFile(e.target.files[0]);
    dz.ondragover = e => { e.preventDefault(); dz.classList.add("dragover"); };
    dz.ondragleave = () => dz.classList.remove("dragover");
    dz.ondrop = e => { e.preventDefault(); dz.classList.remove("dragover"); handleSvgFile(e.dataTransfer.files[0]); };

    ["customId", "customName", "customCategory", "customTags"].forEach(id => {
      $(id).addEventListener("input", updateCustomCli);
      $(id).addEventListener("change", updateCustomCli);
    });

    $("copyCustomCliBtn").onclick = () => copyText($("customCliCmd").textContent, "Copied add_svg_brick.py command!");

    $("downloadCustomMetaBtn").onclick = () => {
      const id = ($("customId").value || "custom_brick").trim();
      const meta = {
        id,
        name: ($("customName").value || id).trim(),
        kind: "static",
        tier: "atom",
        category: $("customCategory").value,
        domains: ["cv", "ml", "general"],
        tags: $("customTags").value.split(",").map(s => s.trim()).filter(Boolean),
        description: `Custom reusable SVG module (${id}).`,
        defaultSize: { w: 96, h: 96 },
        ports: { left: [0, 0.5], right: [1, 0.5], top: [0.5, 0], bottom: [0.5, 1] },
        svgPath: `static/${id}.svg`
      };
      downloadText(`${id}.meta.json`, JSON.stringify(meta, null, 2) + "\n", "application/json");
      showToast(`Downloaded ${id}.meta.json`);
    };

    $("addToSessionBtn").onclick = () => {
      if (!STATE.uploadedSvg) return;
      const id = ($("customId").value || "custom_brick").trim();
      const svgs = {};
      Object.keys(DATA.themes).forEach(t => { svgs[t] = STATE.uploadedSvg; });
      STATE.customBricks.unshift({
        id,
        name: ($("customName").value || id).trim(),
        kind: "static",
        tier: "atom",
        category: $("customCategory").value,
        tags: $("customTags").value.split(",").map(s => s.trim()).filter(Boolean),
        description: "Local preview brick added in this browser session. Run the CLI command to persist it to library/.",
        defaultSize: { w: 96, h: 96 },
        ports: { left: [0, 0.5], right: [1, 0.5], top: [0.5, 0], bottom: [0.5, 1] },
        svgs,
        _local: true
      });
      $("addModal").classList.remove("open");
      initControls();
      renderGrid();
      showToast(`Added "${id}" to browser gallery preview!`);
    };

    initControls();
    renderGrid();
  </script>
</body>
</html>
"""


def generate_gallery_html(library_dir: Path, out_html: Path) -> dict[str, Any]:
    payload = build_gallery_payload(library_dir)
    # Escape </script> defensively when embedding JSON inside <script>
    json_blob = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    html_out = HTML_TEMPLATE.replace("__FIGBRICKS_DATA__", json_blob)
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_out, encoding="utf-8")
    return {
        "out_html": str(out_html),
        "bytes": len(html_out.encode("utf-8")),
        "total_bricks": payload["total"],
        "atoms": payload["atomCount"],
        "composites": payload["compositeCount"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build standalone interactive HTML gallery for FigBricks.")
    parser.add_argument("--library", default=None, help="Optional custom library directory")
    parser.add_argument("--out-html", type=Path, default=SKILL_ROOT.parent.parent / "docs" / "index.html", help="Output HTML file path")
    args = parser.parse_args(argv)

    lib_dir = resolve_library_dir(args.library)
    info = generate_gallery_html(lib_dir, args.out_html)
    print(json.dumps(info, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
