#!/usr/bin/env python3
"""Static validator for FigSmith Scene IR v1.

Performs three layers of checks before export:
1. Structural contract validation (compatible with paper-figure-to-figma v1)
2. Inline SVG safety & portability audit (no <text>, <script>, external URLs)
3. Typography & text-box overflow static precheck (CJK + Latin width heuristic)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = SKILL_ROOT / "schemas" / "scene.v1.schema.json"

HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
HEX_OR_NONE_RE = re.compile(r"^(#[0-9A-Fa-f]{6}|none)$")
PROJECT_ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")
DASH_RE = re.compile(r"^[0-9]+(\.[0-9]+)?(\s+[0-9]+(\.[0-9]+)?)*$")

ALLOWED_SVG_TAGS = {
    "svg",
    "g",
    "defs",
    "path",
    "rect",
    "circle",
    "ellipse",
    "line",
    "polyline",
    "polygon",
    "linearGradient",
    "radialGradient",
    "stop",
    "clipPath",
    "mask",
    "title",
    "desc",
}
FORBIDDEN_SVG_TAGS = {"text", "tspan", "image", "use", "script", "style", "foreignObject"}


@dataclass
class ValidationIssue:
    severity: str  # "error" | "warning"
    code: str
    message: str
    node_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "severity": self.severity,
            "code": self.code,
            "node_id": self.node_id,
            "message": self.message,
        }


@dataclass
class ValidationReport:
    valid: bool
    issues: list[ValidationIssue] = field(default_factory=list)
    stats: dict[str, int] = field(default_factory=dict)

    @property
    def errors(self) -> list[ValidationIssue]:
        return [i for i in self.issues if i.severity == "error"]

    @property
    def warnings(self) -> list[ValidationIssue]:
        return [i for i in self.issues if i.severity == "warning"]

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "error_count": len(self.errors),
            "warning_count": len(self.warnings),
            "stats": self.stats,
            "issues": [i.to_dict() for i in self.issues],
        }


def _local_tag(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def _estimate_char_em(ch: str) -> float:
    code = ord(ch)
    # CJK Unified Ideographs / fullwidth punctuation
    if (
        0x4E00 <= code <= 0x9FFF
        or 0x3000 <= code <= 0x303F
        or 0xFF00 <= code <= 0xFFEF
        or 0x3400 <= code <= 0x4DBF
    ):
        return 1.05
    if ch in "ilIjft1.,:;!'| ":
        return 0.34
    if ch in "MW@#%&":
        return 0.88
    if ch.isupper():
        return 0.68
    return 0.54


def estimate_text_metrics(
    text: str,
    font_size: float,
    weight: str = "Regular",
    line_height: float | None = None,
    runs: list[dict[str, Any]] | None = None,
) -> tuple[float, float]:
    """Return estimated (max_line_width, total_height) in canvas units."""
    # Map per-character effective font size if runs specify smaller sub/superscripts
    char_sizes = [font_size] * len(text)
    for run in runs or []:
        start = run.get("start", 0)
        length = run.get("length", 0)
        rsize = run.get("size")
        if rsize is not None and isinstance(start, int) and isinstance(length, int):
            for idx in range(max(0, start), min(len(text), start + length)):
                char_sizes[idx] = float(rsize)

    bold_mult = 1.06 if "Bold" in weight else 1.0
    lines = text.split("\n")
    max_width = 0.0
    offset = 0
    for line in lines:
        line_w = 0.0
        for i, ch in enumerate(line):
            sz = char_sizes[offset + i] if (offset + i) < len(char_sizes) else font_size
            line_w += _estimate_char_em(ch) * sz * bold_mult
        max_width = max(max_width, line_w)
        offset += len(line) + 1

    eff_lh = float(line_height) if line_height else font_size * 1.25
    total_height = max(1, len(lines)) * eff_lh
    return max_width, total_height


def audit_inline_svg(svg_str: str, node_id: str, issues: list[ValidationIssue]) -> None:
    try:
        root = ET.fromstring(svg_str)
    except ET.ParseError as exc:
        issues.append(ValidationIssue("error", "SVG_PARSE_ERROR", f"Invalid XML in svg node: {exc}", node_id))
        return

    if _local_tag(root.tag) != "svg":
        issues.append(ValidationIssue("error", "SVG_ROOT_INVALID", f"Root tag must be <svg>, got <{_local_tag(root.tag)}>", node_id))
        return

    if not root.attrib.get("viewBox"):
        issues.append(ValidationIssue("error", "SVG_MISSING_VIEWBOX", "Inline SVG must declare a viewBox attribute", node_id))

    # Track objectBoundingBox linearGradients so we can warn on 1D stroked lines/paths
    obb_gradients: set[str] = set()
    for elem in root.iter():
        if _local_tag(elem.tag) == "linearGradient" and elem.attrib.get("id"):
            if elem.attrib.get("gradientUnits", "objectBoundingBox") != "userSpaceOnUse":
                obb_gradients.add(elem.attrib["id"])

    for elem in root.iter():
        tag = _local_tag(elem.tag)
        if tag in FORBIDDEN_SVG_TAGS:
            issues.append(
                ValidationIssue("error", "SVG_FORBIDDEN_TAG", f"Disallowed SVG element <{tag}> (must remain pure vector paths/shapes)", node_id)
            )
        elif tag not in ALLOWED_SVG_TAGS:
            issues.append(
                ValidationIssue("warning", "SVG_UNUSUAL_TAG", f"Uncommon SVG element <{tag}> may not import cleanly into Figma/PPTX", node_id)
            )

        if tag in ("line", "path") and obb_gradients:
            stroke_val = elem.attrib.get("stroke", "")
            m = re.match(r"^url\(#([^)]+)\)$", stroke_val.strip())
            if m and m.group(1) in obb_gradients:
                issues.append(
                    ValidationIssue(
                        "warning",
                        "SVG_OBB_GRADIENT_STROKE",
                        f"Stroke uses objectBoundingBox linearGradient '#{m.group(1)}' on <{tag}>; "
                        "horizontal/vertical lines vanish in SVG renderers unless gradientUnits='userSpaceOnUse' is set",
                        node_id,
                    )
                )

        for attr_name, attr_val in elem.attrib.items():
            clean_attr = _local_tag(attr_name).lower()
            val_low = str(attr_val).lower()
            if clean_attr.startswith("on"):
                issues.append(ValidationIssue("error", "SVG_EVENT_HANDLER", f"Disallowed event attribute '{attr_name}'", node_id))
            if clean_attr == "href" or "href" in clean_attr:
                issues.append(ValidationIssue("error", "SVG_HREF_DISALLOWED", f"Attribute '{attr_name}' is disallowed in self-contained SVG nodes", node_id))
            if "http://" in val_low or "https://" in val_low or "javascript:" in val_low:
                issues.append(ValidationIssue("error", "SVG_EXTERNAL_REF", f"External/script reference disallowed in '{attr_name}'", node_id))


def validate_scene_dict(scene: dict[str, Any]) -> ValidationReport:
    issues: list[ValidationIssue] = []

    # Optional jsonschema check when installed
    try:
        from jsonschema import Draft202012Validator  # type: ignore

        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        validator = Draft202012Validator(schema)
        for err in validator.iter_errors(scene):
            loc = ".".join(str(p) for p in err.path) or "<root>"
            issues.append(ValidationIssue("error", "SCHEMA_ERROR", f"{loc}: {err.message}"))
    except ImportError:
        pass

    # Core structural checks (always run even without jsonschema)
    if scene.get("version") != 1:
        issues.append(ValidationIssue("error", "INVALID_VERSION", "Scene version must be integer 1"))

    pid = scene.get("projectId", "")
    if not isinstance(pid, str) or not PROJECT_ID_RE.fullmatch(pid):
        issues.append(ValidationIssue("error", "INVALID_PROJECT_ID", f"Invalid projectId: {pid!r}"))

    width = scene.get("width", 0)
    height = scene.get("height", 0)
    if not isinstance(width, (int, float)) or width <= 0 or not isinstance(height, (int, float)) or height <= 0:
        issues.append(ValidationIssue("error", "INVALID_CANVAS_SIZE", f"Canvas width/height must be > 0, got {width}x{height}"))

    bg = scene.get("background", "#ffffff")
    if not isinstance(bg, str) or not HEX_OR_NONE_RE.fullmatch(bg):
        issues.append(ValidationIssue("error", "INVALID_BACKGROUND", f"Invalid background color: {bg!r}"))

    nodes = scene.get("nodes")
    if not isinstance(nodes, list) or len(nodes) == 0:
        issues.append(ValidationIssue("error", "EMPTY_NODES", "Scene must contain a non-empty 'nodes' list"))
        return ValidationReport(valid=False, issues=issues, stats={})

    policy = scene.get("typographyPolicy") or {}
    min_font = float(policy.get("minEditorFontSize", 16))
    assets = scene.get("assets") or {}

    seen_ids: set[str] = set()
    counts = {"total": 0, "rect": 0, "text": 0, "svg": 0, "image": 0}

    for idx, node in enumerate(nodes):
        if not isinstance(node, dict):
            issues.append(ValidationIssue("error", "INVALID_NODE", f"Node at index {idx} is not an object"))
            continue

        nid = str(node.get("id", f"<idx:{idx}>"))
        if not node.get("id"):
            issues.append(ValidationIssue("error", "MISSING_NODE_ID", f"Node at index {idx} is missing 'id'"))
        elif nid in seen_ids:
            issues.append(ValidationIssue("error", "DUPLICATE_NODE_ID", f"Duplicate node id '{nid}'", nid))
        else:
            seen_ids.add(nid)

        ntype = node.get("type")
        counts["total"] += 1
        if ntype in counts:
            counts[ntype] += 1
        else:
            issues.append(ValidationIssue("error", "UNKNOWN_NODE_TYPE", f"Unsupported node type: {ntype!r}", nid))
            continue

        x, y, w, h = node.get("x"), node.get("y"), node.get("w"), node.get("h")
        if not all(isinstance(v, (int, float)) for v in (x, y, w, h)) or w <= 0 or h <= 0:
            issues.append(ValidationIssue("error", "INVALID_GEOMETRY", f"Node must have numeric x,y and w>0,h>0", nid))
            continue

        # Warn if completely outside canvas bounds
        if x + w < 0 or y + h < 0 or x > width or y > height:
            issues.append(ValidationIssue("warning", "OUT_OF_CANVAS", f"Node lies outside canvas ({width}x{height})", nid))

        if ntype == "rect":
            fill = node.get("fill")
            if isinstance(fill, str) and not HEX_OR_NONE_RE.fullmatch(fill):
                issues.append(ValidationIssue("error", "INVALID_FILL", f"Invalid rect fill: {fill!r}", nid))
            stroke = node.get("stroke")
            if stroke is not None and (not isinstance(stroke, str) or not HEX_OR_NONE_RE.fullmatch(stroke)):
                issues.append(ValidationIssue("error", "INVALID_STROKE", f"Invalid rect stroke: {stroke!r}", nid))
            dash = node.get("dash")
            if dash is not None and (not isinstance(dash, str) or not DASH_RE.fullmatch(dash)):
                issues.append(ValidationIssue("error", "INVALID_DASH", f"Invalid dash pattern: {dash!r}", nid))

        elif ntype == "text":
            txt = node.get("text")
            size = node.get("size")
            if not isinstance(txt, str):
                issues.append(ValidationIssue("error", "MISSING_TEXT", "Text node missing string 'text'", nid))
                continue
            if not isinstance(size, (int, float)) or size <= 0:
                issues.append(ValidationIssue("error", "INVALID_FONT_SIZE", f"Invalid font size: {size!r}", nid))
                continue

            if size < min_font:
                issues.append(
                    ValidationIssue("warning", "FONT_BELOW_POLICY", f"Font size {size} < typographyPolicy.minEditorFontSize ({min_font})", nid)
                )

            runs = node.get("runs") or []
            for r_idx, run in enumerate(runs):
                st = run.get("start", -1)
                ln = run.get("length", 0)
                if not isinstance(st, int) or not isinstance(ln, int) or st < 0 or ln < 1 or st + ln > len(txt):
                    issues.append(
                        ValidationIssue("error", "RUN_OUT_OF_BOUNDS", f"Run #{r_idx} [{st}:{st+ln}] exceeds text length {len(txt)}", nid)
                    )

            # Static overflow precheck (skip rotated text since box semantics differ)
            if not node.get("angle"):
                est_w, est_h = estimate_text_metrics(
                    txt,
                    float(size),
                    weight=str(node.get("weight", "Regular")),
                    line_height=node.get("lineHeight"),
                    runs=runs,
                )
                w_ratio = est_w / float(w)
                h_ratio = est_h / float(h)
                if w_ratio > 1.12:
                    issues.append(
                        ValidationIssue(
                            "warning",
                            "TEXT_WIDTH_OVERFLOW",
                            f"Estimated text width ({est_w:.1f}) exceeds box width ({w:.1f}, ratio {w_ratio:.2f}); widen box or add \\n",
                            nid,
                        )
                    )
                elif w_ratio > 0.90:
                    issues.append(
                        ValidationIssue(
                            "warning",
                            "TEXT_WIDTH_TIGHT",
                            f"Text width ({est_w:.1f}) is tight inside box ({w:.1f}, ratio {w_ratio:.2f}); recommend >=12% cross-platform margin",
                            nid,
                        )
                    )
                if h_ratio > 1.15:
                    issues.append(
                        ValidationIssue(
                            "warning",
                            "TEXT_HEIGHT_OVERFLOW",
                            f"Estimated text height ({est_h:.1f}) exceeds box height ({h:.1f}, ratio {h_ratio:.2f})",
                            nid,
                        )
                    )

        elif ntype == "svg":
            svg_str = node.get("svg")
            if not isinstance(svg_str, str) or len(svg_str.strip()) < 10:
                issues.append(ValidationIssue("error", "MISSING_SVG", "SVG node missing inline 'svg' string", nid))
            else:
                audit_inline_svg(svg_str, nid, issues)

        elif ntype == "image":
            asset_key = node.get("asset")
            if not asset_key or asset_key not in assets:
                issues.append(ValidationIssue("error", "UNKNOWN_ASSET", f"Image node references missing asset '{asset_key}'", nid))
            else:
                role = assets[asset_key].get("role")
                if role not in ("input_rgb", "output_result"):
                    issues.append(ValidationIssue("error", "INVALID_ASSET_ROLE", f"Asset '{asset_key}' role must be input_rgb or output_result", nid))

    # Deduplicate identical issues (e.g., when jsonschema + manual check both flag)
    deduped: list[ValidationIssue] = []
    seen_keys: set[tuple[str, str, str | None]] = set()
    for iss in issues:
        key = (iss.severity, iss.code, iss.node_id)
        if key not in seen_keys or iss.code == "SCHEMA_ERROR":
            deduped.append(iss)
            seen_keys.add(key)

    has_errors = any(i.severity == "error" for i in deduped)
    return ValidationReport(valid=not has_errors, issues=deduped, stats=counts)


def validate_scene_file(path: Path) -> ValidationReport:
    data = json.loads(path.read_text(encoding="utf-8"))
    return validate_scene_dict(data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a FigSmith scene.json file.")
    parser.add_argument("scene", type=Path, help="Path to scene.json")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Output JSON report")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    args = parser.parse_args(argv)

    if not args.scene.exists():
        print(f"Error: file not found: {args.scene}", file=sys.stderr)
        return 1

    report = validate_scene_file(args.scene)
    if args.as_json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        status = "VALID" if report.valid else "INVALID"
        print(f"[{status}] {args.scene.name} — nodes={report.stats} errors={len(report.errors)} warnings={len(report.warnings)}")
        for issue in report.issues:
            prefix = f"({issue.node_id}) " if issue.node_id else ""
            print(f"  - [{issue.severity.upper()}] {issue.code}: {prefix}{issue.message}")

    if not report.valid or (args.strict and report.warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
