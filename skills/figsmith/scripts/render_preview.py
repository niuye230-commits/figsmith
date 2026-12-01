#!/usr/bin/env python3
"""Tiered headless preview renderer for FigSmith Visual Critic QA.

Tier 1 (PPTX native fidelity): LibreOffice headless -> PDF -> PNG via pypdfium2/pdftoppm.
Tier 2 (Zero-system-dep fallback): Same-source SVG -> PNG via resvg-py (or rsvg-convert).
Always writes preview/whole.png and preview/qa_report.json transparently stating qa_mode.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from scene_to_svg import compile_scene_to_svg  # noqa: E402


def _render_pdf_page_to_png(pdf_path: Path, png_path: Path, dpi: int = 200) -> bool:
    try:
        import pypdfium2 as pdfium  # type: ignore

        pdf = pdfium.PdfDocument(str(pdf_path))
        page = pdf[0]
        scale = dpi / 72.0
        bitmap = page.render(scale=scale)
        pil_img = bitmap.to_pil()
        pil_img.save(png_path, format="PNG")
        return True
    except ImportError:
        pass

    pdftoppm = shutil.which("pdftoppm")
    if pdftoppm:
        prefix = png_path.with_suffix("")
        subprocess.run(
            [pdftoppm, "-png", "-r", str(dpi), "-singlefile", str(pdf_path), str(prefix)],
            check=True,
            capture_output=True,
        )
        return png_path.exists()
    return False


def render_pptx_via_libreoffice(pptx_path: Path, out_png: Path, dpi: int = 200) -> bool:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return False

    with tempfile.TemporaryDirectory(prefix="figsmith_lo_") as tmpdir:
        tmp = Path(tmpdir)
        res = subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(tmp), str(pptx_path)],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            return False
        pdf_path = tmp / (pptx_path.stem + ".pdf")
        if not pdf_path.exists():
            return False
        return _render_pdf_page_to_png(pdf_path, out_png, dpi=dpi)


def render_svg_to_png(svg_path: Path, out_png: Path, scale: float = 2.0) -> str:
    """Render SVG to PNG using resvg_py (preferred) or rsvg-convert CLI."""
    svg_text = svg_path.read_text(encoding="utf-8")

    try:
        import resvg_py  # type: ignore

        png_bytes = resvg_py.svg_to_bytes(svg_string=svg_text, zoom=float(scale))
        out_png.write_bytes(png_bytes)
        return "resvg_py"
    except ImportError:
        pass

    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        subprocess.run(
            [rsvg, "-z", str(scale), "-f", "png", "-o", str(out_png), str(svg_path)],
            check=True,
            capture_output=True,
        )
        return "rsvg-convert"

    raise RuntimeError(
        "No SVG rasterizer found. Install optional render deps (`uv pip install resvg-py`) "
        "or system `rsvg-convert` / LibreOffice."
    )


def generate_preview(
    *,
    out_dir: Path,
    scene_path: Path | None = None,
    svg_path: Path | None = None,
    pptx_path: Path | None = None,
    scale: float = 2.0,
    dpi: int = 200,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    whole_png = out_dir / "whole.png"
    qa_mode = ""
    backend = ""
    notes: list[str] = []

    if pptx_path and pptx_path.exists():
        if render_pptx_via_libreoffice(pptx_path, whole_png, dpi=dpi):
            qa_mode = "libreoffice_native"
            backend = "libreoffice+pdf"
        else:
            notes.append("LibreOffice unavailable or PDF rasterizer missing; falling back to same-source SVG proxy.")

    if not qa_mode:
        actual_svg = svg_path
        if actual_svg is None:
            if scene_path is None:
                raise ValueError("Provide --svg or --scene when rendering without LibreOffice PPTX.")
            scene = json.loads(scene_path.read_text(encoding="utf-8"))
            svg_text = compile_scene_to_svg(scene, base_dir=scene_path.resolve().parent)
            actual_svg = out_dir / "proxy.svg"
            actual_svg.write_text(svg_text, encoding="utf-8")

        backend = render_svg_to_png(actual_svg, whole_png, scale=scale)
        qa_mode = "svg_proxy_only" if pptx_path else "svg_direct"

    img_w, img_h = 0, 0
    try:
        from PIL import Image  # type: ignore

        with Image.open(whole_png) as im:
            img_w, img_h = im.size
    except ImportError:
        pass

    report = {
        "qa_mode": qa_mode,
        "backend": backend,
        "whole_png": str(whole_png),
        "pixel_size": [img_w, img_h],
        "scale": scale,
        "notes": notes,
    }
    report_path = out_dir / "qa_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render visual preview PNG for FigSmith Visual Critic QA.")
    parser.add_argument("--scene", type=Path, default=None, help="Path to scene.json")
    parser.add_argument("--svg", type=Path, default=None, help="Path to existing .svg")
    parser.add_argument("--pptx", type=Path, default=None, help="Path to existing .pptx")
    parser.add_argument("--out-dir", type=Path, required=True, help="Directory for whole.png and qa_report.json")
    parser.add_argument("--scale", type=float, default=2.0, help="SVG rasterization zoom factor (default: 2.0)")
    parser.add_argument("--dpi", type=int, default=200, help="LibreOffice PDF->PNG DPI (default: 200)")
    args = parser.parse_args(argv)

    report = generate_preview(
        out_dir=args.out_dir,
        scene_path=args.scene,
        svg_path=args.svg,
        pptx_path=args.pptx,
        scale=args.scale,
        dpi=args.dpi,
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
