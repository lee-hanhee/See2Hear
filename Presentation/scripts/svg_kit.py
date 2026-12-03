"""Shared pure-SVG design system for See2Hear final presentation slides.

Uses only the Python standard library and embeds Lato (400/700) WOFF2 from
Presentation/reports/svg/architecture.svg so every SVG renders identically
in Google Slides, browsers, Keynote, and Figma without external installs.
"""

from __future__ import annotations

import base64
import html
import re
from pathlib import Path
from typing import Iterable, Sequence

REPO_ROOT = Path(__file__).resolve().parents[2]
PRES_ROOT = Path(__file__).resolve().parents[1]
SVG_OUT = PRES_ROOT / "svg"
PNG_OUT = PRES_ROOT / "png"
FONT_SOURCE_SVG = PRES_ROOT / "reports" / "svg" / "architecture.svg"

# See2Hear house palette (matches architecture.svg, methods.svg, cover.svg)
WHITE = "#FFFFFF"
MINT_BG = "#F1F7F5"
MINT_BORDER = "#D9E8E4"
NAVY = "#1F2C47"
NAVY_SOFT = "#2D3E61"
ORANGE = "#E07F3F"
ORANGE_SOFT = "#FDF3EC"
ORANGE_BORDER = "#F2C4A3"
TEAL = "#3F8080"
TEAL_SOFT = "#E7F2F1"
TEAL_BORDER = "#B6D6D3"
SLATE = "#4D5A70"
MUTED_ON_DARK = "#C9D6E2"
DIM_FILL = "#F5F8F7"
DIM_BORDER = "#CDD9D6"
DIM_TEXT = "#95A4AE"
DIVIDER = "#46557A"
APP_BLUE = "#0040B3"
APP_RED = "#A60D0D"

FONT_FAMILY = "Lato, Helvetica, Arial, sans-serif"

_CACHED_LATO_CSS: str | None = None

# 31 crisp stroked vector icons (centered at 0,0 in roughly -20..+20 space)
ICON_SHAPES: dict[str, str] = {
    "mic": (
        '<rect x="-6.5" y="-16" width="13" height="22" rx="6.5"/>'
        '<path d="M-12.5 -2 V1 A12.5 12.5 0 0 0 12.5 1 V-2 M0 13.5 V19 M-6 19 H6"/>'
    ),
    "camera": (
        '<path d="M-18 -9 H-9 L-5.5 -15 H5.5 L9 -9 H18 V14 H-18 Z"/>'
        '<circle cx="0" cy="2.5" r="6.8"/>'
    ),
    "eye": (
        '<path d="M-19 0 Q0 -14 19 0 Q0 14 -19 0 Z"/>'
        '<circle cx="0" cy="0" r="5.5"/>'
    ),
    "vibrate": (
        '<rect x="-8.5" y="-16" width="17" height="32" rx="3.8"/>'
        '<path d="M-15.5 -8 Q-20 0 -15.5 8 M15.5 -8 Q20 0 15.5 8"/>'
        '<path d="M-21 -12 Q-27 0 -21 12 M21 -12 Q27 0 21 12" opacity="0.65"/>'
    ),
    "speaker": (
        '<path d="M-16 -6 H-8 L2 -14 V14 L-8 6 H-16 Z"/>'
        '<path d="M8 -6.5 Q13 0 8 6.5 M13 -11.5 Q20 0 13 11.5"/>'
    ),
    "hub": (
        '<circle cx="0" cy="0" r="6.5"/>'
        '<circle cx="-14" cy="-12" r="3.5"/><circle cx="14" cy="-12" r="3.5"/>'
        '<circle cx="-14" cy="12" r="3.5"/><circle cx="14" cy="12" r="3.5"/>'
        '<path d="M-5 -4.5 L-11 -9.5 M5 -4.5 L11 -9.5 M-5 4.5 L-11 9.5 M5 4.5 L11 9.5"/>'
    ),
    "target": (
        '<path d="M-16 -7 V-16 H-7 M7 -16 H16 V-7 M16 7 V16 H7 M-7 16 H-16 V7"/>'
        '<circle cx="0" cy="0" r="4.5"/>'
    ),
    "check": '<path d="M-11 1 L-3 9 L12 -8"/>',
    "cross": '<path d="M-9 -9 L9 9 M9 -9 L-9 9"/>',
    "retry": (
        '<path d="M-11 -4 A12 12 0 1 1 -10 7"/>'
        '<path d="M-15 -10 L-11 -3 L-4 -6"/>'
    ),
    "arrow_left": '<path d="M12 0 H-11 M-3 -9 L-12 0 L-3 9"/>',
    "arrow_up": '<path d="M0 12 V-11 M-9 -3 L0 -12 L9 -3"/>',
    "arrow_right": '<path d="M-12 0 H11 M3 -9 L12 0 L3 9"/>',
    "gate": (
        '<rect x="-16" y="-14" width="32" height="21" rx="3"/>'
        '<path d="M0 7 V13 M-6 13 H6"/>'
        '<path d="M0 -10 V3 M-8 -3 L0 -6 L8 -3 M-3 2 L0 0 L3 2"/>'
    ),
    "restaurant": (
        '<path d="M-9 -14 V-3 A4 4 0 0 0 -5 1 V14 M-13 -14 V-5 M-5 -14 V-5"/>'
        '<path d="M7 -14 V14 M7 -14 Q14 -10 13 0 H7"/>'
    ),
    "washroom": (
        '<circle cx="-7" cy="-11" r="3.5"/><path d="M-7 -6 V4 M-11 -3 H-3 M-10 13 L-7 4 L-4 13"/>'
        '<circle cx="7" cy="-11" r="3.5"/><path d="M7 -6 L3 5 H11 L7 -6 M5 5 V13 M9 5 V13"/>'
    ),
    "brain": (
        '<rect x="-14" y="-14" width="28" height="28" rx="6"/>'
        '<circle cx="-5" cy="-4" r="2.2"/><circle cx="5" cy="-4" r="2.2"/><circle cx="0" cy="6" r="2.2"/>'
        '<path d="M-3 -3 L3 -3 M-4 -2 L-1 4 M4 -2 L1 4"/>'
    ),
    "phone": (
        '<rect x="-10" y="-17" width="20" height="34" rx="4"/>'
        '<path d="M-4 12 H4"/>'
    ),
    "search": (
        '<circle cx="-3" cy="-3" r="10"/>'
        '<path d="M4.5 4.5 L14 14"/>'
    ),
    # 12 new icons for icon-first visual design
    "wifi_off": (
        '<path d="M-15 -3 Q0 -15 15 -3 M-10 3 Q0 -5 10 3 M-4 9 Q0 6 4 9"/>'
        '<circle cx="0" cy="14" r="1.8"/>'
        '<path d="M-15 -14 L15 16"/>'
    ),
    "video": (
        '<rect x="-17" y="-11" width="24" height="22" rx="4"/>'
        '<path d="M7 -5 L17 -10 V10 L7 5 Z"/>'
    ),
    "distance": (
        '<path d="M-15 0 H15 M-15 -8 V8 M15 -8 V8"/>'
        '<path d="M-9 -5 L-15 0 L-9 5 M9 -5 L15 0 L9 5"/>'
    ),
    "bbox": (
        '<rect x="-14" y="-11" width="28" height="22" rx="3" stroke-dasharray="5 4"/>'
        '<rect x="-17" y="-14" width="6" height="6" rx="1"/>'
        '<rect x="11" y="8" width="6" height="6" rx="1"/>'
    ),
    "synth": (
        '<path d="M0 -16 L3 -4 L15 0 L3 4 L0 16 L-3 4 L-15 0 L-3 -4 Z"/>'
        '<path d="M12 -13 V-7 M9 -10 H15"/>'
    ),
    "bolt": '<path d="M2 -16 L-11 2 H-1 L-3 16 L11 -2 H1 Z"/>',
    "chat": (
        '<path d="M-16 -12 H16 V8 H-4 L-12 15 V8 H-16 Z"/>'
        '<path d="M-8 -4 H8 M-8 2 H4"/>'
    ),
    "lock": (
        '<rect x="-12" y="-2" width="24" height="17" rx="4"/>'
        '<path d="M-7 -2 V-8 A7 7 0 0 1 7 -8 V-2"/>'
    ),
    "shield": (
        '<path d="M0 -16 L14 -10 V1 C14 9 7 14 0 17 C-7 14 -14 9 -14 1 V-10 Z"/>'
        '<path d="M-5 1 L-1 5 L6 -4"/>'
    ),
    "tap": (
        '<circle cx="0" cy="-4" r="6"/>'
        '<path d="M-12 -4 A12 12 0 0 1 12 -4"/>'
        '<path d="M0 2 V16 M-6 11 L0 16 L6 11"/>'
    ),
    "plane": (
        '<path d="M0 -16 V15 M-15 1 L0 -6 L15 1 M-6 12 L0 9 L6 12"/>'
    ),
    "parallel": (
        '<path d="M-16 0 H-6 L2 -10 H15 M-6 0 L2 10 H15"/>'
        '<path d="M10 -14 L15 -10 L10 -6 M10 6 L15 10 L10 14"/>'
    ),
    "dollar": (
        '<path d="M0 -16 V16"/>'
        '<path d="M9 -9 C9 -13 4 -14 0 -14 C-5 -14 -9 -11 -9 -7 C-9 -3 -5 -1 0 0 C5 1 9 3 9 7 C9 11 5 14 0 14 C-5 14 -9 12 -9 9"/>'
    ),
}


def extract_lato_css() -> str:
    """Return the embedded Lato WOFF2 @font-face CSS from architecture.svg."""
    global _CACHED_LATO_CSS
    if _CACHED_LATO_CSS is None:
        raw = FONT_SOURCE_SVG.read_text(encoding="utf-8")
        match = re.search(r"<style>(.*?)</style>", raw, re.DOTALL)
        if not match:
            raise RuntimeError(f"Could not find embedded Lato <style> in {FONT_SOURCE_SVG}")
        _CACHED_LATO_CSS = match.group(1)
    return _CACHED_LATO_CSS


def export_standalone_icons(out_dir: Path | None = None) -> list[Path]:
    """Export all 31 icons as standalone transparent 64x64 SVGs for reuse."""
    target = out_dir or (SVG_OUT / "icons")
    target.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name, body in sorted(ICON_SHAPES.items()):
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64" '
            f'role="img" aria-label="{esc(name)} icon">\n'
            f'  <g transform="translate(32 32) scale(1.25)" fill="none" stroke="{NAVY}" '
            f'stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">{body}</g>\n'
            f"</svg>\n"
        )
        path = target / f"{name}.svg"
        path.write_text(svg, encoding="utf-8")
        written.append(path)
    return written


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def image_data_uri(path: Path) -> str:
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    ext = path.suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext or 'png'}"
    return f"data:{mime};base64,{data}"


class SvgCanvas:
    """16:9 (1600x900) pure-SVG builder with reusable See2Hear visual primitives."""

    def __init__(
        self,
        width: int = 1600,
        height: int = 900,
        aria_label: str = "",
        title: str = "",
        fit_below_title: bool = False,
    ):
        self.width = width
        self.height = height
        self.aria_label = aria_label
        self.title = title
        self.fit_below_title = fit_below_title
        self._defs: list[str] = []
        self._body: list[str] = []
        self._clip_counter = 0

        for name, color in [
            ("arrow-navy", NAVY),
            ("arrow-orange", ORANGE),
            ("arrow-teal", TEAL),
            ("arrow-dim", DIM_BORDER),
            ("arrow-white", WHITE),
        ]:
            self._defs.append(
                f'<marker id="{name}" viewBox="0 0 10 10" refX="8.8" refY="5" '
                f'markerWidth="7.5" markerHeight="7.5" orient="auto-start-reverse">'
                f'<path d="M0 0.8 L9.5 5 L0 9.2 z" fill="{color}"/></marker>'
            )

        self._defs.append(
            '<filter id="soft-shadow" x="-12%" y="-10%" width="124%" height="126%">'
            '<feDropShadow dx="0" dy="8" stdDeviation="12" flood-color="#1F2C47" flood-opacity="0.12"/>'
            "</filter>"
        )

    def next_clip_id(self, prefix: str = "clip") -> str:
        self._clip_counter += 1
        return f"{prefix}-{self._clip_counter}"

    def add_def(self, markup: str) -> None:
        self._defs.append(markup)

    def add(self, markup: str) -> None:
        self._body.append(markup)

    # ------------------------------------------------------------------
    # Basic shapes & typography
    # ------------------------------------------------------------------

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: str = WHITE,
        stroke: str | None = None,
        stroke_w: float = 1.8,
        rx: float = 16,
        dash: str | None = None,
        opacity: float | None = None,
        extra: str = "",
    ) -> None:
        attrs = [
            f'x="{x:.1f}"',
            f'y="{y:.1f}"',
            f'width="{w:.1f}"',
            f'height="{h:.1f}"',
            f'rx="{rx:.1f}"',
            f'fill="{fill}"',
        ]
        if stroke:
            attrs.append(f'stroke="{stroke}"')
            attrs.append(f'stroke-width="{stroke_w:.1f}"')
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        if opacity is not None:
            attrs.append(f'opacity="{opacity:.2f}"')
        if extra:
            attrs.append(extra)
        self.add(f"<rect {' '.join(attrs)}/>")

    def circle(
        self,
        cx: float,
        cy: float,
        r: float,
        fill: str = ORANGE,
        stroke: str | None = None,
        stroke_w: float = 2.0,
        opacity: float | None = None,
    ) -> None:
        attrs = [f'cx="{cx:.1f}"', f'cy="{cy:.1f}"', f'r="{r:.1f}"', f'fill="{fill}"']
        if stroke:
            attrs.append(f'stroke="{stroke}"')
            attrs.append(f'stroke-width="{stroke_w:.1f}"')
        if opacity is not None:
            attrs.append(f'opacity="{opacity:.2f}"')
        self.add(f"<circle {' '.join(attrs)}/>")

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        stroke: str = NAVY,
        stroke_w: float = 2.4,
        dash: str | None = None,
        marker_end: str | None = None,
        marker_start: str | None = None,
        opacity: float | None = None,
    ) -> None:
        attrs = [
            f'x1="{x1:.1f}"',
            f'y1="{y1:.1f}"',
            f'x2="{x2:.1f}"',
            f'y2="{y2:.1f}"',
            f'stroke="{stroke}"',
            f'stroke-width="{stroke_w:.1f}"',
            'stroke-linecap="round"',
        ]
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        if marker_end:
            attrs.append(f'marker-end="url(#{marker_end})"')
        if marker_start:
            attrs.append(f'marker-start="url(#{marker_start})"')
        if opacity is not None:
            attrs.append(f'opacity="{opacity:.2f}"')
        self.add(f"<line {' '.join(attrs)}/>")

    def polyline_arrow(
        self,
        points: Sequence[tuple[float, float]],
        color: str = NAVY,
        stroke_w: float = 2.6,
        dash: str | None = None,
        radius: float = 12,
        end_arrow: bool = True,
    ) -> None:
        marker_map = {
            NAVY: "arrow-navy",
            ORANGE: "arrow-orange",
            TEAL: "arrow-teal",
            DIM_BORDER: "arrow-dim",
            WHITE: "arrow-white",
        }
        marker = marker_map.get(color, "arrow-navy")
        pts = list(points)
        if len(pts) == 2:
            d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f} L{pts[1][0]:.1f} {pts[1][1]:.1f}"
        else:
            segs = [f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"]
            for i in range(1, len(pts) - 1):
                p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
                v1 = (p1[0] - p0[0], p1[1] - p0[1])
                v2 = (p2[0] - p1[0], p2[1] - p1[1])
                l1 = max(1e-6, (v1[0] ** 2 + v1[1] ** 2) ** 0.5)
                l2 = max(1e-6, (v2[0] ** 2 + v2[1] ** 2) ** 0.5)
                r = min(radius, l1 / 2, l2 / 2)
                a = (p1[0] - v1[0] / l1 * r, p1[1] - v1[1] / l1 * r)
                b = (p1[0] + v2[0] / l2 * r, p1[1] + v2[1] / l2 * r)
                segs.append(f"L{a[0]:.1f} {a[1]:.1f} Q{p1[0]:.1f} {p1[1]:.1f} {b[0]:.1f} {b[1]:.1f}")
            segs.append(f"L{pts[-1][0]:.1f} {pts[-1][1]:.1f}")
            d = " ".join(segs)
        attrs = [
            f'd="{d}"',
            'fill="none"',
            f'stroke="{color}"',
            f'stroke-width="{stroke_w:.1f}"',
            'stroke-linecap="round"',
            'stroke-linejoin="round"',
        ]
        if dash:
            attrs.append(f'stroke-dasharray="{dash}"')
        if end_arrow:
            attrs.append(f'marker-end="url(#{marker})"')
        self.add(f"<path {' '.join(attrs)}/>")

    def text(
        self,
        x: float,
        y: float,
        content: str,
        size: float = 22,
        weight: int = 400,
        color: str = NAVY,
        anchor: str = "start",
        letter_spacing: float | None = None,
        opacity: float | None = None,
    ) -> None:
        attrs = [
            f'x="{x:.1f}"',
            f'y="{y:.1f}"',
            f'font-family="{FONT_FAMILY}"',
            f'font-size="{size:.1f}"',
            f'font-weight="{weight}"',
            f'fill="{color}"',
            f'text-anchor="{anchor}"',
        ]
        if letter_spacing is not None:
            attrs.append(f'letter-spacing="{letter_spacing:.1f}"')
        if opacity is not None:
            attrs.append(f'opacity="{opacity:.2f}"')
        self.add(f"<text {' '.join(attrs)}>{esc(content)}</text>")

    def multiline_text(
        self,
        x: float,
        y: float,
        lines: Sequence[str],
        size: float = 22,
        weight: int = 400,
        color: str = NAVY,
        anchor: str = "middle",
        line_h: float | None = None,
    ) -> None:
        lh = line_h if line_h is not None else size * 1.32
        total = lh * (len(lines) - 1)
        start_y = y - total / 2
        for idx, line in enumerate(lines):
            self.text(x, start_y + idx * lh, line, size=size, weight=weight, color=color, anchor=anchor)

    # ------------------------------------------------------------------
    # House-style cards & badges
    # ------------------------------------------------------------------

    def mint_panel(self, x: float, y: float, w: float, h: float, rx: float = 26) -> None:
        self.rect(x, y, w, h, fill=MINT_BG, stroke=MINT_BORDER, stroke_w=1.8, rx=rx)

    def dark_card(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str = "",
        eyebrow: str | None = None,
        subtitle: str | Sequence[str] | None = None,
        accent: str = ORANGE,
        rx: float = 16,
        title_size: float = 26,
        sub_size: float = 18,
        bar_w: float = 8,
        highlight_ring: str | None = None,
    ) -> None:
        if highlight_ring:
            self.rect(x - 4, y - 4, w + 8, h + 8, fill="none", stroke=highlight_ring, stroke_w=3.2, rx=rx + 3)
        self.rect(x, y, w, h, fill=NAVY, stroke=None, rx=rx)
        r = min(bar_w, rx)
        self.add(
            f'<path d="M{x + bar_w:.1f} {y:.1f} '
            f'A{r:.1f} {r:.1f} 0 0 0 {x:.1f} {y + r:.1f} '
            f'V{y + h - r:.1f} '
            f'A{r:.1f} {r:.1f} 0 0 0 {x + bar_w:.1f} {y + h:.1f} Z" fill="{accent}"/>'
        )
        cx = x + bar_w / 2 + w / 2
        sub_lines: list[str] = []
        if isinstance(subtitle, str) and subtitle:
            sub_lines = [subtitle]
        elif subtitle:
            sub_lines = list(subtitle)

        blocks: list[tuple[str, float, int, str, float | None]] = []
        if eyebrow:
            blocks.append((eyebrow, 13.5, 700, MUTED_ON_DARK, 2.0))
        if title:
            blocks.append((title, title_size, 700, WHITE, None))
        for sl in sub_lines:
            blocks.append((sl, sub_size, 400, MUTED_ON_DARK, None))

        if not blocks:
            return
        heights = [b[1] for b in blocks]
        gaps = []
        for idx in range(len(blocks) - 1):
            if idx == 0 and eyebrow:
                gaps.append(12)
            elif blocks[idx][1] == title_size and title:
                gaps.append(12)
            else:
                gaps.append(8)
        total_h = sum(heights) + sum(gaps)
        cur_y = y + (h - total_h) / 2
        for idx, (txt, sz, wt, col, sp) in enumerate(blocks):
            cur_y += sz * 0.82
            self.text(cx, cur_y, txt, size=sz, weight=wt, color=col, anchor="middle", letter_spacing=sp)
            if idx < len(gaps):
                cur_y += sz * 0.18 + gaps[idx]

    def white_card(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        stroke: str = TEAL,
        stroke_w: float = 2.0,
        rx: float = 16,
        shadow: bool = False,
    ) -> None:
        extra = 'filter="url(#soft-shadow)"' if shadow else ""
        self.rect(x, y, w, h, fill=WHITE, stroke=stroke, stroke_w=stroke_w, rx=rx, extra=extra)

    def pill(
        self,
        cx: float,
        cy: float,
        w: float,
        h: float,
        label: str,
        fill: str = TEAL_SOFT,
        stroke: str | None = TEAL_BORDER,
        text_color: str = NAVY,
        size: float = 18,
        weight: int = 700,
    ) -> None:
        self.rect(cx - w / 2, cy - h / 2, w, h, fill=fill, stroke=stroke, stroke_w=1.6, rx=h / 2)
        self.text(cx, cy + size * 0.34, label, size=size, weight=weight, color=text_color, anchor="middle")

    # ------------------------------------------------------------------
    # Clean stroked vector icon library
    # ------------------------------------------------------------------

    def icon(
        self,
        name: str,
        cx: float,
        cy: float,
        color: str = WHITE,
        scale: float = 1.0,
        stroke_w: float = 2.8,
    ) -> None:
        if name not in ICON_SHAPES:
            raise ValueError(f"Unknown icon: {name}")
        g_open = (
            f'<g transform="translate({cx:.1f} {cy:.1f}) scale({scale:.3f})" '
            f'fill="none" stroke="{color}" stroke-width="{stroke_w:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round">'
        )
        self.add(f"{g_open}{ICON_SHAPES[name]}</g>")

    def icon_badge(
        self,
        cx: float,
        cy: float,
        r: float,
        icon_name: str,
        fill: str = ORANGE,
        icon_color: str = WHITE,
        icon_scale: float | None = None,
    ) -> None:
        self.circle(cx, cy, r, fill=fill)
        sc = icon_scale if icon_scale is not None else r / 26.0
        self.icon(icon_name, cx, cy, color=icon_color, scale=sc, stroke_w=2.9)

    # ------------------------------------------------------------------
    # Photo embedding helper (base64 PNG clipped inside rounded viewport)
    # ------------------------------------------------------------------

    def embed_image(
        self,
        path: Path,
        x: float,
        y: float,
        w: float,
        h: float,
        rx: float = 16,
        img_x: float | None = None,
        img_y: float | None = None,
        img_w: float | None = None,
        img_h: float | None = None,
        preserve_aspect: str = "xMidYMid slice",
    ) -> None:
        cid = self.next_clip_id("img")
        self.add_def(
            f'<clipPath id="{cid}">'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}"/>'
            f"</clipPath>"
        )
        uri = image_data_uri(path)
        ix = x if img_x is None else img_x
        iy = y if img_y is None else img_y
        iw = w if img_w is None else img_w
        ih = h if img_h is None else img_h
        self.add(
            f'<image href="{uri}" x="{ix:.1f}" y="{iy:.1f}" width="{iw:.1f}" height="{ih:.1f}" '
            f'preserveAspectRatio="{preserve_aspect}" clip-path="url(#{cid})"/>'
        )

    # ------------------------------------------------------------------
    # Icon-Only Wayfinding Components (0 words!) + Minimal 4-Word Minimap
    # ------------------------------------------------------------------

    def draw_step_bar(self, active_step: int, x: float = 1272, y: float = 26, w: float = 276) -> None:
        """Icon-only 4-step progress strip in the top-right header (0 words): mic -> eye -> target -> speaker."""
        steps = [
            (1, "mic"),
            (2, "eye"),
            (3, "target"),
            (4, "speaker"),
        ]
        r = 21
        cy = y + r
        xs = [1296.0, 1372.0, 1448.0, 1524.0]
        for idx in range(3):
            self.line(
                xs[idx] + r + 5,
                cy,
                xs[idx + 1] - r - 5,
                cy,
                stroke=ORANGE if (idx + 1) < active_step else DIM_BORDER,
                stroke_w=2.8,
            )
        for idx, (num, icon_name) in enumerate(steps):
            cx = xs[idx]
            if num == active_step:
                self.circle(cx, cy, r + 2.5, fill="none", stroke=ORANGE, stroke_w=2.8)
                self.icon_badge(cx, cy, r, icon_name, fill=NAVY, icon_color=ORANGE, icon_scale=0.84)
            elif num < active_step:
                self.circle(cx, cy, r, fill=TEAL_SOFT, stroke=TEAL, stroke_w=2.0)
                self.icon(icon_name, cx, cy, color=TEAL, scale=0.80, stroke_w=2.6)
            else:
                self.circle(cx, cy, r, fill=DIM_FILL, stroke=DIM_BORDER, stroke_w=1.6)
                self.icon(icon_name, cx, cy, color=DIM_TEXT, scale=0.80, stroke_w=2.4)

    def draw_zoom_breadcrumb(self, active: Iterable[str], y: float = 26) -> None:
        """Icon-only top-right 4-subsystem breadcrumb (0 words): eye, mic, vibrate, hub."""
        active_set = set(active)
        chips = [
            ("vision", "eye"),
            ("language", "mic"),
            ("haptic", "vibrate"),
            ("orchestration", "hub"),
        ]
        r = 22
        gap = 16
        total_w = len(chips) * (2 * r) + (len(chips) - 1) * gap
        cur_x = self.width - 55 - total_w + r
        cy = y + r
        for key, icon_name in chips:
            is_on = key in active_set
            if is_on:
                self.circle(cur_x, cy, r + 2.5, fill="none", stroke=ORANGE, stroke_w=2.8)
                self.icon_badge(cur_x, cy, r, icon_name, fill=NAVY, icon_color=ORANGE, icon_scale=0.85)
            else:
                self.circle(cur_x, cy, r, fill=DIM_FILL, stroke=DIM_BORDER, stroke_w=1.6)
                self.icon(icon_name, cur_x, cy, color=DIM_TEXT, scale=0.80, stroke_w=2.4)
            cur_x += 2 * r + gap

    def draw_subsystem_minimap(
        self,
        active_nodes: Iterable[str],
        active_edges: Iterable[tuple[str, str]],
        node_subtitles: dict[str, str] | None = None,
        edge_labels: dict[tuple[str, str], str] | None = None,
    ) -> None:
        """Minimal 4-word right-side 4-subsystem minimap (Language, Vision, Orchestration, Haptic)."""
        active_n = set(active_nodes)
        active_e = set(active_edges)

        px, py, pw, ph = 1020, 114, 525, 744
        self.mint_panel(px, py, pw, ph, rx=28)

        boxes = {
            "language": (px + 32, py + 38, 218, 166, "Language", "mic"),
            "vision": (px + 275, py + 38, 218, 166, "Vision", "eye"),
            "orchestration": (px + 70, py + 288, 385, 164, "Orchestration", "hub"),
            "haptic": (px + 124, py + 534, 277, 162, "Haptic", "vibrate"),
        }

        edges_geom = {
            ("language", "orchestration"): [(px + 123, py + 204), (px + 123, py + 286)],
            ("orchestration", "language"): [(px + 173, py + 288), (px + 173, py + 206)],
            ("orchestration", "vision"): [(px + 353, py + 288), (px + 353, py + 206)],
            ("vision", "orchestration"): [(px + 403, py + 204), (px + 403, py + 286)],
            ("orchestration", "haptic"): [(px + 262, py + 452), (px + 262, py + 532)],
        }

        for key, pts in edges_geom.items():
            is_act = key in active_e
            col = ORANGE if is_act else DIM_BORDER
            sw = 4.2 if is_act else 1.8
            self.polyline_arrow(pts, color=col, stroke_w=sw, end_arrow=True)

        for key, (bx, by, bw, bh, title, icon_name) in boxes.items():
            is_act = key in active_n
            if is_act:
                self.rect(bx - 4, by - 4, bw + 8, bh + 8, fill="none", stroke=ORANGE, stroke_w=3.2, rx=20)
                self.rect(bx, by, bw, bh, fill=NAVY, stroke=None, rx=16)
                self.add(
                    f'<path d="M{bx + 8:.1f} {by:.1f} A8 8 0 0 0 {bx:.1f} {by + 8:.1f} '
                    f'V{by + bh - 8:.1f} A8 8 0 0 0 {bx + 8:.1f} {by + bh:.1f} Z" fill="{ORANGE}"/>'
                )
                self.icon_badge(bx + bw / 2, by + 58, 28, icon_name, fill=ORANGE, icon_color=WHITE)
                self.text(bx + bw / 2, by + 126, title, size=24, weight=700, color=WHITE, anchor="middle")
            else:
                self.rect(bx, by, bw, bh, fill=DIM_FILL, stroke=DIM_BORDER, stroke_w=1.8, rx=16)
                self.circle(bx + bw / 2, by + 58, 26, fill="#E5ECEA")
                self.icon(icon_name, bx + bw / 2, by + 58, color=DIM_TEXT, scale=0.95, stroke_w=2.4)
                self.text(bx + bw / 2, by + 126, title, size=23, weight=700, color=DIM_TEXT, anchor="middle")

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------

    def _render_title_header(self) -> str:
        if not self.title:
            return ""
        n = len(self.title)
        size = 38 if n <= 48 else (36 if n <= 56 else 34)
        return (
            '<g data-role="slide-title">\n'
            f'  <text x="55" y="62" font-family="Lato, sans-serif" font-size="{size}" '
            f'font-weight="700" fill="{NAVY}" text-anchor="start">{esc(self.title)}</text>\n'
            f'  <line x1="55" y1="90" x2="1545" y2="90" stroke="{MINT_BORDER}" stroke-width="2.0"/>\n'
            f'  <rect x="55" y="88" width="88" height="4.5" rx="2.2" fill="{ORANGE}"/>\n'
            "</g>\n"
        )

    def render(self) -> str:
        lato_css = extract_lato_css()
        aria = f' role="img" aria-label="{esc(self.aria_label)}"' if self.aria_label else ""
        defs_xml = "".join(self._defs)
        bg_xml = f'<rect width="{self.width}" height="{self.height}" fill="{WHITE}"/>\n'
        title_xml = self._render_title_header()
        body_xml = "\n".join(self._body)
        if self.title and self.fit_below_title:
            body_block = f'<g transform="translate(72 68) scale(0.91)">\n{body_xml}\n</g>\n'
        else:
            body_block = f"{body_xml}\n"
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
            f'width="{self.width}" height="{self.height}"{aria}>\n'
            f"<style>{lato_css}</style>\n"
            f"<defs>{defs_xml}</defs>\n"
            f"{bg_xml}"
            f"{title_xml}"
            f"{body_block}"
            f"</svg>\n"
        )

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.render(), encoding="utf-8")
        return path
