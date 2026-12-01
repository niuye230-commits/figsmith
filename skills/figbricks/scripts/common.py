#!/usr/bin/env python3
"""Shared utilities for FigBricks: library resolution, themes, SVG templating,
namespace isolation, port geometry, and optional PNG rendering.

Core SVG functionality uses Python stdlib only. PNG rendering optionally uses
`resvg_py` (and `PIL` for debug overlays / contact sheets).
"""

from __future__ import annotations

import html
import json
import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
THEMES_PATH = SKILL_ROOT / "themes" / "presets.json"
DEFAULT_THEME_NAME = "cvpr_blue"

TOKEN_RE = re.compile(r"\{\{\s*([a-zA-Z0-9_.-]+)(?:\|([^}]*))?\s*\}\}")
HEX_RE = re.compile(r"^#([0-9A-Fa-f]{6})$")


DEFAULT_USER_LIBRARY_REL = Path(".cache") / "figsmith" / "user_bricks"


def resolve_builtin_library_dir() -> Path:
    """Return the read-only built-in brick library bundled inside SKILL_ROOT."""
    return (SKILL_ROOT / "library").resolve()


def resolve_user_library_dir(explicit: str | Path | None = None) -> Path:
    """Resolve the writable user overlay library (`~/.cache/figsmith/user_bricks`)."""
    if explicit:
        return Path(explicit).expanduser().resolve()
    env_dir = os.environ.get("FIGBRICKS_USER_LIBRARY")
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    return (Path.home() / DEFAULT_USER_LIBRARY_REL).resolve()


def resolve_library_dir(explicit: str | Path | None = None) -> Path:
    """Resolve the primary brick library directory.

    Priority:
    1. Explicit CLI argument (`--library`)
    2. `FIGBRICKS_LIBRARY` environment variable
    3. `SKILL_ROOT/config.json` -> `libraryDir` (if present and exists)
    4. `SKILL_ROOT/library` (built-in default)
    """
    if explicit:
        return Path(explicit).expanduser().resolve()
    env_dir = os.environ.get("FIGBRICKS_LIBRARY")
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    cfg_path = SKILL_ROOT / "config.json"
    if cfg_path.exists():
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            lib_dir = cfg.get("libraryDir")
            if lib_dir:
                p = Path(lib_dir).expanduser().resolve()
                if p.exists():
                    return p
        except (OSError, json.JSONDecodeError):
            pass
    return resolve_builtin_library_dir()


def resolve_library_layers(
    explicit_library: str | Path | None = None,
    explicit_user_library: str | Path | None = None,
) -> tuple[Path, Path | None]:
    """Return `(primary_builtin_dir, optional_user_overlay_dir)`.

    When `--library` or `FIGBRICKS_LIBRARY` is explicitly set (and no explicit
    `--user-library` is provided), returns `(explicit_dir, None)` for clean isolation.
    Otherwise returns `(builtin_dir, user_overlay_dir)` so built-in read-only bricks
    and `~/.cache/figsmith/user_bricks/` user-harvested bricks merge automatically.
    """
    if explicit_library or os.environ.get("FIGBRICKS_LIBRARY"):
        primary = resolve_library_dir(explicit_library)
        user_dir = resolve_user_library_dir(explicit_user_library) if explicit_user_library else None
        return primary, user_dir
    primary = resolve_library_dir(None)
    user_dir = resolve_user_library_dir(explicit_user_library)
    if user_dir == primary:
        return primary, None
    return primary, user_dir


def load_theme_presets() -> dict[str, dict[str, str]]:
    return json.loads(THEMES_PATH.read_text(encoding="utf-8"))


def resolve_theme(
    theme_spec: str | dict[str, Any] | None = None,
    overrides: dict[str, str] | None = None,
) -> dict[str, str]:
    """Resolve a theme preset name or {preset, overrides} object into a flat dict."""
    presets = load_theme_presets()
    base_name = DEFAULT_THEME_NAME
    extra: dict[str, str] = {}

    if isinstance(theme_spec, str) and theme_spec:
        base_name = theme_spec
    elif isinstance(theme_spec, dict):
        base_name = theme_spec.get("preset", DEFAULT_THEME_NAME)
        if isinstance(theme_spec.get("overrides"), dict):
            extra.update(theme_spec["overrides"])
        else:
            # Allow passing raw token dict directly
            for k, v in theme_spec.items():
                if k not in ("preset", "overrides") and isinstance(v, str):
                    extra[k] = v

    if base_name not in presets:
        available = ", ".join(sorted(presets.keys()))
        raise ValueError(f"Unknown theme preset '{base_name}'. Available: {available}")

    merged = dict(presets[base_name])
    merged.update(extra)
    if overrides:
        merged.update(overrides)
    return merged


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    m = HEX_RE.match(hex_color.strip())
    if not m:
        return (43, 108, 176)
    val = m.group(1)
    return (int(val[0:2], 16), int(val[2:4], 16), int(val[4:6], 16))


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return "#{:02X}{:02X}{:02X}".format(
        max(0, min(255, int(round(r)))),
        max(0, min(255, int(round(g)))),
        max(0, min(255, int(round(b)))),
    )


def mix_hex(color_a: str, color_b: str, ratio_b: float) -> str:
    """Linearly blend color_a toward color_b by ratio_b in [0, 1]."""
    ra, ga, ba = hex_to_rgb(color_a)
    rb, gb, bb = hex_to_rgb(color_b)
    t = max(0.0, min(1.0, ratio_b))
    return rgb_to_hex(
        ra + (rb - ra) * t,
        ga + (gb - ga) * t,
        ba + (bb - ba) * t,
    )


def lighten(hex_color: str, amount: float = 0.25) -> str:
    return mix_hex(hex_color, "#FFFFFF", amount)


def darken(hex_color: str, amount: float = 0.22) -> str:
    return mix_hex(hex_color, "#0F172A", amount)


def esc(text: Any) -> str:
    return html.escape(str(text), quote=True)


def substitute_tokens(
    svg_text: str,
    theme: dict[str, str],
    params: dict[str, Any] | None = None,
) -> str:
    """Replace `{{token}}` and `{{token|default}}` placeholders safely.

    Checks `params` first, then `theme`, then optional fallback after `|`.
    Text values from `params` are XML-escaped.
    """
    params = params or {}

    def _repl(match: re.Match[str]) -> str:
        key = match.group(1)
        default = match.group(2)
        if key in params and params[key] is not None:
            val = str(params[key])
            # Colors stay literal; text gets XML escaped
            return val if HEX_RE.match(val) else esc(val)
        if key in theme and theme[key] is not None:
            return str(theme[key])
        if default is not None:
            return default
        return match.group(0)

    return TOKEN_RE.sub(_repl, svg_text)


def namespace_svg_ids(svg_text: str, prefix: str) -> str:
    """Prefix all internal SVG `id` attributes and references (`url(#...)`, `href="#..."`)
    so multiple brick instances can coexist safely inside one assembled SVG."""
    ids = set(re.findall(r'(?<![A-Za-z0-9_-])id="([^"]+)"', svg_text))
    if not ids:
        return svg_text

    # Sort longest first to avoid substring collisions
    for orig_id in sorted(ids, key=len, reverse=True):
        new_id = f"{prefix}{orig_id}"
        svg_text = re.sub(
            rf'(?<![A-Za-z0-9_-])id="{re.escape(orig_id)}"',
            f'id="{new_id}"',
            svg_text,
        )
        svg_text = svg_text.replace(f"url(#{orig_id})", f"url(#{new_id})")
        svg_text = svg_text.replace(f'href="#{orig_id}"', f'href="#{new_id}"')
        svg_text = svg_text.replace(f'xlink:href="#{orig_id}"', f'xlink:href="#{new_id}"')
    return svg_text


def strip_svg_wrapper(svg_text: str) -> tuple[str, list[float]]:
    """Extract inner XML content and parsed [minX, minY, w, h] viewBox from an SVG string."""
    text = svg_text.strip()
    text = re.sub(r"^<\?xml[^>]*\?>\s*", "", text)
    text = re.sub(r"^<!DOCTYPE[^>]*>\s*", "", text)

    vb_match = re.search(r'viewBox\s*=\s*"([^"]+)"', text)
    if vb_match:
        parts = [float(x) for x in re.split(r"[\s,]+", vb_match.group(1).strip()) if x]
        if len(parts) == 4:
            vb = parts
        else:
            vb = [0.0, 0.0, 100.0, 100.0]
    else:
        w_m = re.search(r'\bwidth\s*=\s*"([0-9.]+)', text)
        h_m = re.search(r'\bheight\s*=\s*"([0-9.]+)', text)
        vb = [0.0, 0.0, float(w_m.group(1)) if w_m else 100.0, float(h_m.group(1)) if h_m else 100.0]

    open_end = text.find(">")
    close_start = text.rfind("</svg>")
    if open_end != -1 and close_start != -1:
        inner = text[open_end + 1 : close_start].strip()
    else:
        inner = text
    return inner, vb


def validate_svg_string(svg_text: str) -> list[str]:
    """Run static safety & structure checks on an SVG string. Returns list of errors."""
    errors: list[str] = []
    lower = svg_text.lower()
    if "<script" in lower:
        errors.append("Forbidden <script> tag found in SVG.")
    if "<foreignobject" in lower:
        errors.append("Forbidden <foreignObject> tag found in SVG (breaks resvg/Illustrator/PPTX).")
    if "viewbox" not in lower:
        errors.append("Missing viewBox attribute on root <svg>.")
    try:
        root = ET.fromstring(svg_text.strip())
        if not root.tag.endswith("svg"):
            errors.append(f"Root tag must be <svg>, got <{root.tag}>.")
    except ET.ParseError as exc:
        errors.append(f"Malformed SVG XML: {exc}")
    return errors


def load_registry(library_dir: Path, user_library_dir: Path | None = None) -> dict[str, Any]:
    """Load built-in registry and overlay any user-harvested bricks from `user_library_dir`."""
    reg_path = library_dir / "registry.json"
    base_bricks: list[dict[str, Any]] = []
    if reg_path.exists():
        base_bricks = json.loads(reg_path.read_text(encoding="utf-8")).get("bricks", [])

    merged: dict[str, dict[str, Any]] = {}
    for entry in base_bricks:
        e = dict(entry)
        e.setdefault("origin", "builtin")
        e["_libraryDir"] = str(library_dir)
        merged[e["id"]] = e

    if user_library_dir and user_library_dir.exists():
        user_entries = _scan_library_entries(user_library_dir, origin="user")
        for e in user_entries:
            merged[e["id"]] = e

    return {"version": 1, "bricks": sorted(merged.values(), key=lambda b: b["id"])}


def _scan_library_entries(folder_root: Path, *, origin: str = "builtin") -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    scan_specs = [
        ("static", "*.meta.json", "atom"),
        ("parametric", "*.meta.json", "atom"),
        ("composites", "*.composite.json", "composite"),
    ]
    for sub, pattern, default_tier in scan_specs:
        folder = folder_root / sub
        if not folder.exists():
            continue
        for meta_path in sorted(folder.glob(pattern)):
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            entry: dict[str, Any] = {
                "id": meta["id"],
                "name": meta["name"],
                "kind": meta["kind"],
                "tier": meta.get("tier", default_tier),
                "category": meta["category"],
                "domains": meta.get("domains", ["general"]),
                "tags": meta.get("tags", []),
                "description": meta["description"],
                "defaultSize": meta["defaultSize"],
                "ports": sorted(list((meta.get("ports") or {}).keys())),
                "metaPath": f"{sub}/{meta_path.name}",
                "origin": origin,
                "_libraryDir": str(folder_root),
            }
            if meta["kind"] == "composite":
                uses = sorted({b["brick"] for b in (meta.get("recipe") or {}).get("bricks", [])})
                entry["usesAtoms"] = uses
            entries.append(entry)
    return entries


def save_registry(library_dir: Path, registry: dict[str, Any]) -> None:
    library_dir.mkdir(parents=True, exist_ok=True)
    reg_path = library_dir / "registry.json"
    cleaned = []
    for b in sorted(registry.get("bricks", []), key=lambda x: x["id"]):
        cleaned.append({k: v for k, v in b.items() if not k.startswith("_")})
    reg_path.write_text(json.dumps({"version": 1, "bricks": cleaned}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_brick_meta(
    brick_id: str,
    library_dir: Path,
    user_library_dir: Path | None = None,
) -> dict[str, Any]:
    """Load full metadata dict for an atom or composite brick (User Overlay overrides Built-in)."""
    search_roots: list[tuple[Path, str]] = []
    if user_library_dir and user_library_dir.exists():
        search_roots.append((user_library_dir, "user"))
    search_roots.append((library_dir, "builtin"))

    for root, origin in search_roots:
        candidates = [
            root / "static" / f"{brick_id}.meta.json",
            root / "parametric" / f"{brick_id}.meta.json",
            root / "composites" / f"{brick_id}.composite.json",
        ]
        for p in candidates:
            if p.exists():
                meta = json.loads(p.read_text(encoding="utf-8"))
                meta["_metaPath"] = str(p)
                meta["_libraryDir"] = str(root)
                meta["_origin"] = origin
                return meta

    raise KeyError(
        f"Brick '{brick_id}' not found in libraries: {[str(r) for r, _ in search_roots]}"
    )


def substitute_obj(obj: Any, theme: dict[str, str], params: dict[str, Any]) -> Any:
    """Recursively substitute `{{token|default}}` placeholders in strings inside dicts/lists.
    Runs up to 3 passes so param defaults referencing theme tokens (e.g. `{{accent}}`) resolve cleanly."""
    if isinstance(obj, str):
        def _repl(match: re.Match[str]) -> str:
            key = match.group(1)
            default = match.group(2)
            if key in params and params[key] is not None and str(params[key]) != "":
                return str(params[key])
            if key in theme and theme[key] is not None:
                return str(theme[key])
            if default is not None:
                return default
            return match.group(0)
        cur = obj
        for _ in range(3):
            nxt = TOKEN_RE.sub(_repl, cur)
            if nxt == cur:
                break
            cur = nxt
        return cur
    if isinstance(obj, list):
        return [substitute_obj(v, theme, params) for v in obj]
    if isinstance(obj, dict):
        return {k: substitute_obj(v, theme, params) for k, v in obj.items()}
    return obj


def render_svg_to_png(
    svg_text: str,
    png_path: Path,
    *,
    scale: float = 2.0,
    background: str | None = None,
) -> Path:
    """Rasterize an SVG string to a crisp PNG file using `resvg_py`."""
    try:
        import resvg_py
    except ImportError as exc:
        raise RuntimeError(
            "PNG rendering requires `resvg-py`. Run with `uv run --with resvg-py --with Pillow python ...`"
        ) from exc

    # resvg_py accepts zoom via width/height or zoom parameter
    _, vb = strip_svg_wrapper(svg_text)
    target_w = max(1, int(round(vb[2] * scale)))
    target_h = max(1, int(round(vb[3] * scale)))

    png_bytes = resvg_py.svg_to_bytes(svg_string=svg_text, width=target_w, height=target_h)
    png_path.parent.mkdir(parents=True, exist_ok=True)

    if background and background.lower() != "none":
        try:
            from io import BytesIO
            from PIL import Image

            fg = Image.open(BytesIO(png_bytes)).convert("RGBA")
            r, g, b = hex_to_rgb(background)
            bg = Image.new("RGBA", fg.size, (r, g, b, 255))
            bg.alpha_composite(fg)
            bg.convert("RGB").save(png_path, format="PNG")
            return png_path
        except ImportError:
            pass

    png_path.write_bytes(png_bytes)
    return png_path


def resolve_port_xy(
    brick_box: tuple[float, float, float, float],
    ports: dict[str, list[float]],
    port_name: str,
) -> tuple[float, float]:
    """Convert a brick's normalized port [u, v] into absolute canvas (x, y)."""
    x, y, w, h = brick_box
    default_ports = {
        "left": [0.0, 0.5],
        "right": [1.0, 0.5],
        "top": [0.5, 0.0],
        "bottom": [0.5, 1.0],
        "center": [0.5, 0.5],
        "top_left": [0.0, 0.0],
        "top_right": [1.0, 0.0],
        "bottom_left": [0.0, 1.0],
        "bottom_right": [1.0, 1.0],
    }
    uv = ports.get(port_name) or default_ports.get(port_name)
    if uv is None:
        available = ", ".join(sorted(set(ports.keys()) | set(default_ports.keys())))
        raise KeyError(f"Unknown port '{port_name}'. Available: {available}")
    return (x + uv[0] * w, y + uv[1] * h)


def infer_port_normal(port_name: str) -> tuple[float, float]:
    """Return outward unit normal vector for a named port to make routing clean."""
    p = port_name.lower()
    if p.startswith("left") or p.endswith("_left"):
        return (-1.0, 0.0)
    if p.startswith("right") or p.endswith("_right"):
        return (1.0, 0.0)
    if p.startswith("top"):
        return (0.0, -1.0)
    if p.startswith("bottom"):
        return (0.0, 1.0)
    return (0.0, 0.0)
