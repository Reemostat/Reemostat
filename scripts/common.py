"""Shared configuration and SVG framing; no runtime dependencies."""
import json
import os
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BG = "#0d1117"
BORDER = "#26303c"
FG = "#d2d9e3"
MUTED = "#8490a0"
GREEN = "#7ee787"
FONT = "'DejaVu Sans Mono', 'SFMono-Regular', Consolas, monospace"


def config():
    return json.loads((ROOT / "profile.json").read_text())


def static():
    return os.environ.get("STATIC") == "1"


def text(x, y, value, size=12, fill=FG, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(str(value))}</text>'


def frame(width, height, title, description):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
        f'<rect x="0.5" y="0.5" width="{width-1}" height="{height-1}" rx="12" fill="{BG}" stroke="{BORDER}"/>',
        f'<g font-family="{FONT}">',
        '<circle cx="20" cy="22" r="4" fill="#ff5f57"/><circle cx="34" cy="22" r="4" fill="#febc2e"/><circle cx="48" cy="22" r="4" fill="#28c840"/>',
        text(64, 26, title, 10, MUTED),
        f'<path d="M1 44H{width-1}" stroke="{BORDER}"/>',
    ]


def save_svg(path, parts):
    Path(path).write_text("\n".join(parts + ["</g></svg>"]), encoding="utf-8")


def reveal(delay):
    if static():
        return ""
    return f'<animate attributeName="opacity" values="0;1" dur="0.32s" begin="{delay:.2f}s" fill="freeze"/>'
