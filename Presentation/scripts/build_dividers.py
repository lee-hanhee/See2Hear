"""Generate section divider ("breather") slides: horizontal white/light-teal split in the See2Hear style."""

from __future__ import annotations

from pathlib import Path

from svg_kit import (
    NAVY,
    ORANGE,
    SVG_OUT,
    TEAL_BORDER,
    SvgCanvas,
)

OUT_DIR = SVG_OUT / "dividers"

# (slug, title lines, 2x2 icon motif for the right panel)
SECTIONS = [
    ("design", ["Design and", "Subsystems"], ["eye", "mic", "vibrate", "hub"]),
    ("evaluation", ["Evaluation &", "Discussion"], ["target", "check", "bolt", "chat"]),
]

# Divider slides have no title header; build_final_presentation exempts them from the title check.
DIVIDER_FILES = {f"divider_{slug}.svg" for slug, *_ in SECTIONS}

SPLIT_Y = 540  # horizontal color split: white top, light teal bottom
FONT = 'font-family="Lato, Helvetica, Arial, sans-serif"'


def build_divider(index: int) -> Path:
    slug, lines, motif = SECTIONS[index]
    title = " ".join(lines)
    c = SvgCanvas(aria_label=f"Section divider: {title}.")

    # Horizontal split: white top (canvas background), light teal bottom, orange seam
    c.rect(0, SPLIT_Y, 1600, 900 - SPLIT_Y, fill=TEAL_BORDER, rx=0)
    c.rect(0, SPLIT_Y - 5, 1600, 10, fill=ORANGE, rx=0)

    # Top: big one-line navy title + orange bar
    c.add(f'<text x="112" y="360" {FONT} font-size="112" font-weight="900" letter-spacing="-2" '
          f'fill="{NAVY}">{title.replace("&", "&amp;")}</text>')
    c.rect(118, 408, 110, 9, fill=ORANGE, rx=4.5)

    # Bottom: row of navy icon tiles (orange icons) + small wordmark
    tile, gap = 150, 32
    ty = SPLIT_Y + (900 - SPLIT_Y - tile) / 2
    for k, icon_name in enumerate(motif):
        tx = 112 + k * (tile + gap)
        c.rect(tx, ty, tile, tile, fill=NAVY, rx=24)
        c.icon(icon_name, tx + tile / 2, ty + tile / 2, color=ORANGE, scale=2.3, stroke_w=2.4)
    c.add(f'<text x="1488" y="{ty + tile / 2 + 14:.1f}" {FONT} font-size="44" font-weight="900" '
          f'letter-spacing="-1" fill="{NAVY}" text-anchor="end">See<tspan fill="{ORANGE}">2</tspan>Hear</text>')

    return c.save(OUT_DIR / f"divider_{slug}.svg")


def build_all() -> list[Path]:
    return [build_divider(i) for i in range(len(SECTIONS))]


if __name__ == "__main__":
    for p in build_all():
        print("Built", p)
