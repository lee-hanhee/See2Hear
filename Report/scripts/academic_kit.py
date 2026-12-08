"""Shared pure-SVG design system for LaTeX-aligned academic figures in Report/.

Uses only the Python standard library. Automatically embeds Latin Modern Roman
(Computer Modern) OTF fonts from the local TeX Live installation when present,
falling back cleanly to STIX Two Text / Times New Roman / Georgia serif.

Zero embedded figure/caption titles and zero presentation chrome: figures are
built with tight viewBox bounds ready for direct LaTeX `\\includegraphics` and
GitHub README embedding.
"""

from __future__ import annotations

import base64
import html
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Iterable, Sequence

_EMBED_IMAGE_CACHE: dict[tuple[Path, int], tuple[str, str]] = {}


def _encode_image_for_svg(image_path: Path, max_dim: int = 960) -> tuple[str, str]:
    """Return (mime, base64_data), downscaling large PNGs via macOS sips when available."""
    key = (image_path, max_dim)
    if key in _EMBED_IMAGE_CACHE:
        return _EMBED_IMAGE_CACHE[key]

    sips_bin = Path("/usr/bin/sips")
    if sips_bin.exists() and image_path.stat().st_size > 250_000:
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
            tmp_path = Path(tmp.name)
        try:
            res = subprocess.run(
                [
                    str(sips_bin),
                    "-s",
                    "format",
                    "jpeg",
                    "-s",
                    "formatOptions",
                    "88",
                    "-Z",
                    str(max_dim),
                    str(image_path),
                    "--out",
                    str(tmp_path),
                ],
                capture_output=True,
                check=False,
            )
            if res.returncode == 0 and tmp_path.exists() and tmp_path.stat().st_size > 0:
                encoded = ("image/jpeg", base64.b64encode(tmp_path.read_bytes()).decode("ascii"))
                _EMBED_IMAGE_CACHE[key] = encoded
                return encoded
        finally:
            tmp_path.unlink(missing_ok=True)

    ext = image_path.suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else "image/png"
    encoded = (mime, base64.b64encode(image_path.read_bytes()).decode("ascii"))
    _EMBED_IMAGE_CACHE[key] = encoded
    return encoded

REPO_ROOT = Path(__file__).resolve().parents[2]
REPORT_ROOT = Path(__file__).resolve().parents[1]
SVG_OUT = REPORT_ROOT / "svg"
PNG_OUT = REPORT_ROOT / "png"
GIF_OUT = REPORT_ROOT / "gif"

CHROME_BIN = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")

LM_FONT_DIRS = (
    Path("/Library/TeX/Root/texmf-dist/fonts/opentype/public/lm"),
    Path("/usr/local/texlive/2024/texmf-dist/fonts/opentype/public/lm"),
    Path("/usr/local/texlive/2025/texmf-dist/fonts/opentype/public/lm"),
)

# ----------------------------------------------------------------------
# Academic Palette (Report steel-blue/slate + VGGT pastel schematic tones)
# ----------------------------------------------------------------------
WHITE = "#FFFFFF"
INK = "#1E2B38"
INK_MUTED = "#4A5A6A"
INK_FAINT = "#8896A4"
RULE = "#CBD5E1"
ARROW_GRAY = "#5C6B7A"
DASH_BORDER = "#94A3B8"
DASH_BG = "#F8FAFC"

# Report steel-blue family (matches LaTeX tables & dataset distribution bar charts)
STEEL = "#4A6B82"
STEEL_DARK = "#2F4A5E"
STEEL_SOFT = "#ECF2F6"
STEEL_BORDER = "#A9C0D0"
STEEL_PALE = "#C5D0D8"

# VGGT soft blue (Language / Fast detection track)
BLUE = "#3D6A99"
BLUE_SOFT = "#EAF2FB"
BLUE_BORDER = "#8EB4DC"

# VGGT warm amber (Slow verification / High haptic / Highlight)
AMBER = "#B56B12"
AMBER_SOFT = "#FFF6DF"
AMBER_BORDER = "#DFB259"

# VGGT soft sage (Haptics / Verified / Outputs)
SAGE = "#3B7049"
SAGE_SOFT = "#EAF5EC"
SAGE_BORDER = "#8FBD9A"

# Single restrained warm accent (active lock / error cells only)
TERRA = "#B85D43"
TERRA_SOFT = "#F8ECE8"
TERRA_BORDER = "#D9A596"

# Soft coral (alias kept for backwards compatibility)
CORAL = "#B85D43"
CORAL_SOFT = "#F8ECE8"
CORAL_BORDER = "#D9A596"

# Neutral cells
ZERO_BG = "#F6F8FA"
ZERO_BORDER = "#E2E8F0"

FONT_FAMILY = '"Latin Modern Roman", "STIX Two Text", "Times New Roman", Georgia, serif'
MONO_FAMILY = '"Menlo", "SF Mono", "Courier New", monospace'

_CACHED_FONT_CSS: str | None = None

# Clean minimal stroked icons (centered at 0,0 in roughly -16..+16 space)
ICON_SHAPES: dict[str, str] = {
    "mic": (
        '<rect x="-5.5" y="-14" width="11" height="19" rx="5.5"/>'
        '<path d="M-11 -2 V1 A11 11 0 0 0 11 1 V-2 M0 12 V17 M-5.5 17 H5.5"/>'
    ),
    "camera": (
        '<path d="M-15 -8 H-7.5 L-4.5 -13 H4.5 L7.5 -8 H15 V12 H-15 Z"/>'
        '<circle cx="0" cy="2" r="5.8"/>'
    ),
    "eye": (
        '<path d="M-16 0 Q0 -11 16 0 Q0 11 -16 0 Z"/>'
        '<circle cx="0" cy="0" r="4.6"/>'
    ),
    "vibrate": (
        '<rect x="-7" y="-13.5" width="14" height="27" rx="3.2"/>'
        '<path d="M-13 -7 Q-17 0 -13 7 M13 -7 Q17 0 13 7"/>'
        '<path d="M-18 -10 Q-23 0 -18 10 M18 -10 Q23 0 18 10" opacity="0.6"/>'
    ),
    "vibrate_off": (
        '<rect x="-6.5" y="-12.5" width="13" height="25" rx="3.0" opacity="0.55"/>'
        '<path d="M-12 -6.5 Q-15.5 0 -12 6.5 M12 -6.5 Q15.5 0 12 6.5" opacity="0.45"/>'
        '<path d="M-14 -13 L14 13"/>'
    ),
    "speaker": (
        '<path d="M-14 -5 H-7 L2 -12 V12 L-7 5 H-14 Z"/>'
        '<path d="M7 -5.5 Q11.5 0 7 5.5 M11.5 -10 Q17.5 0 11.5 10"/>'
    ),
    "target": (
        '<path d="M-14 -6 V-14 H-6 M6 -14 H14 V-6 M14 6 V14 H6 M-6 14 H-14 V6"/>'
        '<circle cx="0" cy="0" r="3.8"/>'
    ),
    "check": '<path d="M-10 1 L-2.5 8.5 L11 -7.5"/>',
    "cross": '<path d="M-8 -8 L8 8 M8 -8 L-8 8"/>',
    "retry": (
        '<path d="M-9.5 -3.5 A10.5 10.5 0 1 1 -8.5 6"/>'
        '<path d="M-13.5 -9 L-9.5 -2.5 L-3.5 -5.5"/>'
    ),
    "lock": (
        '<rect x="-10" y="-2" width="20" height="15" rx="3"/>'
        '<path d="M-6 -2 V-7 A6 6 0 0 1 6 -7 V-2"/>'
        '<circle cx="0" cy="5.5" r="1.8"/>'
    ),
    "arrow_left": '<path d="M10 0 H-10 M-3 -7.5 L-10.5 0 L-3 7.5"/>',
    "arrow_up": '<path d="M0 10 V-10 M-7.5 -3 L0 -10.5 L7.5 -3"/>',
    "arrow_right": '<path d="M-10 0 H10 M3 -7.5 L10.5 0 L3 7.5"/>',
    "bolt": '<path d="M2 -14 L-9 2 H0 L-2 14 L9 -2 H0 Z"/>',
    "phone": '<rect x="-8.5" y="-14.5" width="17" height="29" rx="3.4"/><path d="M-3.5 10 H3.5"/>',
    "plane": '<path d="M0 -14 V13 M-13 1 L0 -4 L13 1 M-5 11 L0 9 L5 11"/>',
    "chat": '<path d="M-13 -10 H13 V5 H-2 L-9 12 V5 H-13 Z M-7 -4 H7 M-7 0 H3"/>',
    "shield": '<path d="M0 -14 L12 -9 V2 C12 9 6 13 0 15 C-6 13 -12 9 -12 2 V-9 Z"/>',
    "search": '<circle cx="-2.5" cy="-2.5" r="8.5"/><path d="M3.8 3.8 L12 12"/>',
    "wifi_off": (
        '<path d="M-13 -2 Q0 -13 13 -2 M-8.5 3 Q0 -4 8.5 3 M-3.5 8 Q0 5 3.5 8"/>'
        '<circle cx="0" cy="12" r="1.5"/>'
        '<path d="M-13 -12 L13 14"/>'
    ),
    "distance": '<path d="M-13 0 H13 M-8 -5 L-13 0 L-8 5 M8 -5 L13 0 L8 5"/>',
    "washroom": (
        '<circle cx="-6" cy="-9.5" r="3"/><path d="M-6 -5 V3.5 M-9.5 -2.5 H-2.5 M-8.5 11.5 L-6 3.5 L-3.5 11.5"/>'
        '<circle cx="6" cy="-9.5" r="3"/><path d="M6 -5 L2.5 4.5 H9.5 L6 -5 M4.2 4.5 V11.5 M7.8 4.5 V11.5"/>'
    ),
    "restaurant": (
        '<path d="M-7.5 -12 V-2.5 A3.5 3.5 0 0 0 -4 1 V12 M-11 -12 V-4.5 M-4 -12 V-4.5"/>'
        '<path d="M6 -12 V12 M6 -12 Q12 -8.5 11 0 H6"/>'
    ),
    "hub": (
        '<circle cx="0" cy="0" r="5.5"/>'
        '<circle cx="-12" cy="-10" r="3"/><circle cx="12" cy="-10" r="3"/>'
        '<circle cx="-12" cy="10" r="3"/><circle cx="12" cy="10" r="3"/>'
        '<path d="M-4.5 -3.8 L-9.5 -8 M4.5 -3.8 L9.5 -8 M-4.5 3.8 L-9.5 8 M4.5 3.8 L9.5 8"/>'
    ),
    "gate": (
        '<rect x="-13.5" y="-12" width="27" height="18" rx="2.5"/>'
        '<path d="M0 6 V11.5 M-5 11.5 H5"/>'
        '<path d="M0 -8.5 V2.5 M-6.5 -2.5 L0 -5.5 L6.5 -2.5"/>'
    ),
}


def load_latin_modern_css() -> str:
    """Load Latin Modern Roman OTF faces as base64 @font-face CSS (cached)."""
    global _CACHED_FONT_CSS
    if _CACHED_FONT_CSS is not None:
        return _CACHED_FONT_CSS

    font_dir = next((d for d in LM_FONT_DIRS if (d / "lmroman10-regular.otf").exists()), None)
    if font_dir is None:
        _CACHED_FONT_CSS = ""
        return _CACHED_FONT_CSS

    specs = (
        ("lmroman10-regular.otf", 400, "normal"),
        ("lmroman10-bold.otf", 700, "normal"),
        ("lmroman10-italic.otf", 400, "italic"),
    )
    rules: list[str] = []
    for fname, weight, style in specs:
        fpath = font_dir / fname
        if not fpath.exists():
            continue
        b64 = base64.b64encode(fpath.read_bytes()).decode("ascii")
        rules.append(
            f'@font-face{{font-family:"Latin Modern Roman";font-weight:{weight};'
            f'font-style:{style};src:url(data:font/otf;base64,{b64}) format("opentype");}}'
        )
    _CACHED_FONT_CSS = "\n".join(rules)
    return _CACHED_FONT_CSS


def _arrow_marker(mid: str, color: str) -> str:
    return (
        f'<marker id="{mid}" viewBox="0 0 10 10" refX="8.4" refY="5" '
        f'markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">'
        f'<path d="M 1 1.4 L 8.8 5 L 1 8.6 L 2.8 5 Z" fill="{color}"/></marker>'
    )


def _rounded_polyline_path(points: Sequence[tuple[float, float]], radius: float = 8.0) -> str:
    pts = list(points)
    if len(pts) < 2:
        return ""
    if len(pts) == 2 or radius <= 0:
        head = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
        rest = " ".join(f"L{x:.1f} {y:.1f}" for x, y in pts[1:])
        return f"{head} {rest}"
    cmds = [f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
        v1x, v1y = p0[0] - p1[0], p0[1] - p1[1]
        v2x, v2y = p2[0] - p1[0], p2[1] - p1[1]
        d1 = (v1x * v1x + v1y * v1y) ** 0.5
        d2 = (v2x * v2x + v2y * v2y) ** 0.5
        if d1 == 0 or d2 == 0:
            cmds.append(f"L{p1[0]:.1f} {p1[1]:.1f}")
            continue
        r = min(radius, d1 / 2.2, d2 / 2.2)
        ax, ay = p1[0] + v1x / d1 * r, p1[1] + v1y / d1 * r
        bx, by = p1[0] + v2x / d2 * r, p1[1] + v2y / d2 * r
        cmds.append(f"L{ax:.1f} {ay:.1f} Q{p1[0]:.1f} {p1[1]:.1f} {bx:.1f} {by:.1f}")
    cmds.append(f"L{pts[-1][0]:.1f} {pts[-1][1]:.1f}")
    return " ".join(cmds)


class AcademicCanvas:
    """Tight, title-free vector SVG canvas tailored for LaTeX academic figures."""

    def __init__(self, width: int, height: int, aria_label: str = "") -> None:
        self.width = int(width)
        self.height = int(height)
        self.aria_label = aria_label
        self._defs: list[str] = []
        self._body: list[str] = []
        self._clip_counter = 0

    def next_clip_id(self, prefix: str = "clip") -> str:
        self._clip_counter += 1
        return f"{prefix}-{self._clip_counter}"

    def add_def(self, raw: str) -> None:
        self._defs.append(raw)

    def add(self, raw: str) -> None:
        self._body.append(raw)

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        fill: str = WHITE,
        stroke: str | None = None,
        stroke_w: float = 1.4,
        rx: float = 0.0,
        dash: str | None = None,
        opacity: float | None = None,
    ) -> None:
        attrs = [
            f'x="{x:.1f}"',
            f'y="{y:.1f}"',
            f'width="{w:.1f}"',
            f'height="{h:.1f}"',
            f'fill="{fill}"',
        ]
        if rx > 0:
            attrs.append(f'rx="{rx:.1f}"')
        if stroke:
            attrs.append(f'stroke="{stroke}" stroke-width="{stroke_w:.2f}"')
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        if opacity is not None:
            attrs.append(f'opacity="{opacity:.2f}"')
        self.add(f'<rect {" ".join(attrs)}/>')

    def box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        fill: str = WHITE,
        stroke: str = STEEL_BORDER,
        stroke_w: float = 1.4,
        rx: float = 8.0,
        dash: str | None = None,
    ) -> None:
        self.rect(x, y, w, h, fill=fill, stroke=stroke, stroke_w=stroke_w, rx=rx, dash=dash)

    def dashed_group(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        fill: str = DASH_BG,
        stroke: str = DASH_BORDER,
        stroke_w: float = 1.5,
        rx: float = 14.0,
        dash: str = "6 4",
    ) -> None:
        self.rect(x, y, w, h, fill=fill, stroke=stroke, stroke_w=stroke_w, rx=rx, dash=dash)

    def circle(
        self,
        cx: float,
        cy: float,
        r: float,
        *,
        fill: str = WHITE,
        stroke: str | None = None,
        stroke_w: float = 1.4,
        opacity: float | None = None,
    ) -> None:
        attrs = [f'cx="{cx:.1f}"', f'cy="{cy:.1f}"', f'r="{r:.1f}"', f'fill="{fill}"']
        if stroke:
            attrs.append(f'stroke="{stroke}" stroke-width="{stroke_w:.2f}"')
        if opacity is not None:
            attrs.append(f'opacity="{opacity:.2f}"')
        self.add(f'<circle {" ".join(attrs)}/>')

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        *,
        stroke: str = RULE,
        stroke_w: float = 1.3,
        dash: str | None = None,
        marker_start: str | None = None,
        marker_end: str | None = None,
        opacity: float | None = None,
    ) -> None:
        attrs = [
            f'x1="{x1:.1f}"',
            f'y1="{y1:.1f}"',
            f'x2="{x2:.1f}"',
            f'y2="{y2:.1f}"',
            f'stroke="{stroke}"',
            f'stroke-width="{stroke_w:.2f}"',
            'stroke-linecap="round"',
        ]
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        if marker_start:
            attrs.append(f'marker-start="url(#{marker_start})"')
        if marker_end:
            attrs.append(f'marker-end="url(#{marker_end})"')
        if opacity is not None:
            attrs.append(f'opacity="{opacity:.2f}"')
        self.add(f'<line {" ".join(attrs)}/>')

    def marker_for_color(self, color: str) -> str:
        mapping = {
            ARROW_GRAY: "arrow-gray",
            INK: "arrow-ink",
            STEEL: "arrow-steel",
            BLUE: "arrow-blue",
            AMBER: "arrow-amber",
            SAGE: "arrow-sage",
            CORAL: "arrow-coral",
        }
        return mapping.get(color, "arrow-gray")

    def polyline_arrow(
        self,
        points: Sequence[tuple[float, float]],
        *,
        color: str = ARROW_GRAY,
        stroke_w: float = 1.6,
        dash: str | None = None,
        radius: float = 8.0,
        both: bool = False,
    ) -> None:
        d = _rounded_polyline_path(points, radius=radius)
        marker = self.marker_for_color(color)
        attrs = [
            f'd="{d}"',
            'fill="none"',
            f'stroke="{color}"',
            f'stroke-width="{stroke_w:.2f}"',
            'stroke-linecap="round"',
            'stroke-linejoin="round"',
            f'marker-end="url(#{marker})"',
        ]
        if both:
            attrs.append(f'marker-start="url(#{marker})"')
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        self.add(f'<path {" ".join(attrs)}/>')

    def curved_arrow(
        self,
        d: str,
        *,
        color: str = ARROW_GRAY,
        stroke_w: float = 1.6,
        dash: str | None = None,
    ) -> None:
        marker = self.marker_for_color(color)
        attrs = [
            f'd="{d}"',
            'fill="none"',
            f'stroke="{color}"',
            f'stroke-width="{stroke_w:.2f}"',
            'stroke-linecap="round"',
            f'marker-end="url(#{marker})"',
        ]
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        self.add(f'<path {" ".join(attrs)}/>')

    def text(
        self,
        x: float,
        y: float,
        content: str,
        *,
        size: float = 15.0,
        weight: int = 400,
        italic: bool = False,
        color: str = INK,
        anchor: str = "start",
        mono: bool = False,
        letter_spacing: float | None = None,
        rotate: float | None = None,
    ) -> None:
        fam = MONO_FAMILY if mono else FONT_FAMILY
        attrs = [
            f'x="{x:.1f}"',
            f'y="{y:.1f}"',
            f'font-family={html.escape(repr(fam)).replace(chr(39), chr(34))}' if False else f"font-family='{fam}'",
            f'font-size="{size:.1f}"',
            f'font-weight="{weight}"',
            f'fill="{color}"',
            f'text-anchor="{anchor}"',
        ]
        if italic:
            attrs.append('font-style="italic"')
        if letter_spacing is not None:
            attrs.append(f'letter-spacing="{letter_spacing:.2f}"')
        if rotate is not None:
            attrs.append(f'transform="rotate({rotate:.1f} {x:.1f} {y:.1f})"')
        self.add(f'<text {" ".join(attrs)}>{html.escape(content)}</text>')

    def text_lines(
        self,
        x: float,
        y: float,
        lines: Iterable[str],
        *,
        size: float = 15.0,
        line_h: float | None = None,
        weight: int = 400,
        italic: bool = False,
        color: str = INK,
        anchor: str = "middle",
    ) -> None:
        step = line_h if line_h is not None else size * 1.28
        for idx, line in enumerate(lines):
            self.text(
                x,
                y + idx * step,
                line,
                size=size,
                weight=weight,
                italic=italic,
                color=color,
                anchor=anchor,
            )

    def pill(
        self,
        cx: float,
        cy: float,
        w: float,
        h: float,
        label: str,
        *,
        fill: str = STEEL_SOFT,
        stroke: str | None = STEEL_BORDER,
        stroke_w: float = 1.2,
        text_color: str = INK,
        size: float = 13.5,
        weight: int = 700,
        italic: bool = False,
    ) -> None:
        self.rect(cx - w / 2, cy - h / 2, w, h, fill=fill, stroke=stroke, stroke_w=stroke_w, rx=h / 2)
        self.text(cx, cy + size * 0.34, label, size=size, weight=weight, italic=italic, color=text_color, anchor="middle")

    def icon(
        self,
        name: str,
        cx: float,
        cy: float,
        *,
        color: str = STEEL_DARK,
        scale: float = 0.85,
        stroke_w: float = 1.8,
    ) -> None:
        shape = ICON_SHAPES[name]
        self.add(
            f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale:.3f})" '
            f'fill="none" stroke="{color}" stroke-width="{stroke_w:.2f}" '
            f'stroke-linecap="round" stroke-linejoin="round">{shape}</g>'
        )

    def icon_badge(
        self,
        cx: float,
        cy: float,
        r: float,
        name: str,
        *,
        fill: str = STEEL_SOFT,
        stroke: str = STEEL_BORDER,
        icon_color: str = STEEL_DARK,
        icon_scale: float | None = None,
        stroke_w: float = 1.8,
    ) -> None:
        self.circle(cx, cy, r, fill=fill, stroke=stroke, stroke_w=1.2)
        sc = icon_scale if icon_scale is not None else (r / 24.0)
        self.icon(name, cx, cy, color=icon_color, scale=sc, stroke_w=stroke_w)

    def draw_human(self, cx: float, cy: float, scale: float = 1.0) -> None:
        """Draw a clean minimal geometric human avatar in unified slate/steel style."""
        self.add(
            f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale:.3f})">'
            f'<circle cx="0" cy="0" r="34" fill="{STEEL_SOFT}" stroke="{STEEL_BORDER}" stroke-width="1.5"/>'
            f'<circle cx="0" cy="-10" r="10.5" fill="{WHITE}" stroke="{STEEL_DARK}" stroke-width="2.0"/>'
            f'<path d="M-19 20 C-19 7, -10 2, 0 2 C10 2, 19 7, 19 20" '
            f'fill="{WHITE}" stroke="{STEEL_DARK}" stroke-width="2.0" stroke-linecap="round"/>'
            f'</g>'
        )

    def draw_robot(self, cx: float, cy: float, scale: float = 1.0, speaking: bool = False) -> None:
        """Draw a clean minimal academic assistant robot in unified steel-blue style."""
        mouth = (
            f'<rect x="-6" y="4.5" width="12" height="4.5" rx="2.2" fill="{TERRA}"/>'
            if speaking
            else f'<path d="M-6 6 Q0 10.5 6 6" fill="none" stroke="{STEEL_DARK}" stroke-width="1.8" stroke-linecap="round"/>'
        )
        self.add(
            f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale:.3f})">'
            f'<circle cx="0" cy="0" r="34" fill="{STEEL_SOFT}" stroke="{STEEL}" stroke-width="1.5"/>'
            f'<line x1="0" y1="-16" x2="0" y2="-23" stroke="{STEEL_DARK}" stroke-width="2.0" stroke-linecap="round"/>'
            f'<circle cx="0" cy="-25" r="2.8" fill="{TERRA if speaking else STEEL}" stroke="{STEEL_DARK}" stroke-width="1.3"/>'
            f'<rect x="-22" y="-7" width="4" height="10" rx="2" fill="{STEEL_PALE}" stroke="{STEEL_DARK}" stroke-width="1.4"/>'
            f'<rect x="18" y="-7" width="4" height="10" rx="2" fill="{STEEL_PALE}" stroke="{STEEL_DARK}" stroke-width="1.4"/>'
            f'<rect x="-18" y="-16" width="36" height="30" rx="8" fill="{STEEL}" stroke="{STEEL_DARK}" stroke-width="1.8"/>'
            f'<rect x="-13" y="-10" width="26" height="12" rx="4.5" fill="{WHITE}"/>'
            f'<circle cx="-5.5" cy="-4" r="2.4" fill="{STEEL_DARK}"/>'
            f'<circle cx="5.5" cy="-4" r="2.4" fill="{STEEL_DARK}"/>'
            f'<rect x="-9" y="3" width="18" height="8" rx="3" fill="{WHITE}" opacity="0.92"/>'
            f'{mouth}'
            f'</g>'
        )

    def embed_image(
        self,
        image_path: Path,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        rx: float = 6.0,
        img_x: float | None = None,
        img_y: float | None = None,
        img_w: float | None = None,
        img_h: float | None = None,
        border_stroke: str | None = None,
        border_w: float = 1.2,
    ) -> None:
        mime, b64 = _encode_image_for_svg(image_path)
        cid = self.next_clip_id("imgclip")
        self.add_def(
            f'<clipPath id="{cid}"><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}"/></clipPath>'
        )
        ix = x if img_x is None else img_x
        iy = y if img_y is None else img_y
        iw = w if img_w is None else img_w
        ih = h if img_h is None else img_h
        self.add(
            f'<image href="data:{mime};base64,{b64}" x="{ix:.1f}" y="{iy:.1f}" '
            f'width="{iw:.1f}" height="{ih:.1f}" preserveAspectRatio="none" clip-path="url(#{cid})"/>'
        )
        if border_stroke:
            self.rect(x, y, w, h, fill="none", stroke=border_stroke, stroke_w=border_w, rx=rx)

    def to_svg(self) -> str:
        font_css = load_latin_modern_css()
        markers = "\n    ".join(
            [
                _arrow_marker("arrow-gray", ARROW_GRAY),
                _arrow_marker("arrow-ink", INK),
                _arrow_marker("arrow-steel", STEEL),
                _arrow_marker("arrow-blue", BLUE),
                _arrow_marker("arrow-amber", AMBER),
                _arrow_marker("arrow-sage", SAGE),
                _arrow_marker("arrow-coral", CORAL),
            ]
        )
        extra_defs = "\n    ".join(self._defs)
        style_block = f"    <style>{font_css}</style>\n" if font_css else ""
        aria = f' role="img" aria-label="{html.escape(self.aria_label)}"' if self.aria_label else ""
        body_str = "\n  ".join(self._body)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}"{aria}>\n'
            f"  <defs>\n"
            f"{style_block}"
            f"    {markers}\n"
            f"    {extra_defs}\n"
            f"  </defs>\n"
            f'  <rect width="{self.width}" height="{self.height}" fill="{WHITE}"/>\n'
            f"  {body_str}\n"
            f"</svg>\n"
        )

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_svg(), encoding="utf-8")
        return path


def parse_viewbox(svg_path: Path) -> tuple[int, int]:
    root = ET.fromstring(svg_path.read_text(encoding="utf-8"))
    vb = root.attrib.get("viewBox", "")
    parts = [float(p) for p in vb.split()]
    if len(parts) != 4:
        raise ValueError(f"{svg_path}: invalid viewBox {vb!r}")
    return int(round(parts[2])), int(round(parts[3]))


def export_png(svg_path: Path, png_path: Path, scale: float = 3.0) -> Path:
    """Render an SVG to a crisp high-DPI PNG using headless Chrome at exact viewBox size."""
    if not CHROME_BIN.exists():
        raise FileNotFoundError(f"Google Chrome not found at {CHROME_BIN}")
    w, h = parse_viewbox(svg_path)
    png_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(CHROME_BIN),
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        f"--window-size={w},{h}",
        f"--force-device-scale-factor={scale:g}",
        f"--screenshot={png_path}",
        svg_path.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0 or not png_path.exists():
        raise RuntimeError(
            f"Failed to render {svg_path.name} -> {png_path}: rc={res.returncode}\n{res.stderr.strip()}"
        )
    return png_path
