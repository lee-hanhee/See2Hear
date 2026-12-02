"""Generate Section 0 (Background & Problem Description) presentation SVGs."""

from __future__ import annotations

import re
from pathlib import Path

from svg_kit import (
    MINT_BORDER,
    NAVY,
    ORANGE,
    PRES_ROOT,
    SLATE,
    SVG_OUT,
    TEAL,
    WHITE,
    SvgCanvas,
)

OUT_DIR = SVG_OUT / "background"
COVER_SVG = PRES_ROOT / "reports" / "svg" / "cover.svg"


def build_00_title() -> Path:
    """Progress-update cover at deck size, with the gate matching the next slides."""
    raw = COVER_SVG.read_text(encoding="utf-8")
    match = re.fullmatch(r"\s*<svg\b[^>]*>(.*)</svg>\s*", raw, re.DOTALL)
    if not match or raw.count("Gate 3") != 1:
        raise RuntimeError(f"Unexpected cover layout in {COVER_SVG}")
    # Slogan centered under the speaker + haptic badges (cover coords: badges at x=1401/1581, y=828, r=66)
    slogan = (
        '<text x="1491" y="978" font-family="Lato, Helvetica, Arial, sans-serif" font-size="46" '
        f'font-weight="700" fill="{NAVY}" text-anchor="middle" letter-spacing="0.5" xml:space="preserve">'
        f'Point<tspan fill="{ORANGE}">.</tspan>  Feel<tspan fill="{ORANGE}">.</tspan>  '
        f'Hear<tspan fill="{ORANGE}">.</tspan></text>'
    )
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" width="1600" height="900" '
        'role="img" aria-label="See2Hear final presentation title slide. Point. Feel. Hear.">\n'
        f'<g transform="scale({1600 / 1920:.6f})">{match.group(1).replace("Gate 3", "Gate 4")}{slogan}</g>\n</svg>\n'
    )
    path = OUT_DIR / "00_title.svg"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")
    return path


def build_01_assistance_gap() -> Path:
    c = SvgCanvas(
        title="Airport assistance stops at the gate",
        fit_below_title=True,
        aria_label=(
            "Family and friends assist at the entrance and airport staff assist at check-in. "
            "At the gate, a question mark shows no one assists."
        ),
    )
    y, h, w, tip = 210, 290, 408, 72
    stages = [
        (60, TEAL, "Entrance", ["Assisted by", "family & friends"]),
        (560, NAVY, "Check-in", ["Assisted by", "airport staff"]),
        (1060, ORANGE, "Gate", ["?"]),
    ]
    for idx, (x, fill, title, below) in enumerate(stages):
        notch = f"L{x + tip} {y + h / 2} " if idx else ""
        c.add(
            f'<path d="M{x} {y} H{x + w} L{x + w + tip} {y + h / 2} L{x + w} {y + h} H{x} {notch}Z" '
            f'fill="{fill}" stroke="{fill}" stroke-width="10" stroke-linejoin="round"/>'
        )
        cx = x + w / 2 + (tip / 2 if not idx else tip * 0.75)
        c.text(cx, y + h / 2 + 17, title, size=50, weight=700, color=WHITE, anchor="middle")
        if below == ["?"]:
            c.text(cx, 632, "?", size=96, weight=700, color=ORANGE, anchor="middle")
        else:
            c.text(cx, 582, below[0], size=34, color=NAVY, anchor="middle")
            c.text(cx, 630, below[1], size=34, weight=700, color=NAVY, anchor="middle")

    return c.save(OUT_DIR / "01_assistance_gap.svg")


MIRROR_X = 1572  # the terminal is symmetric about x = 786


def _poly(c: SvgCanvas, pts: str, fill: str, stroke: str = "none") -> None:
    c.add(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="0.8" stroke-linejoin="round"/>')


def _planter(c: SvgCanvas, x: float, y: float, scale: float = 1.0, flip: bool = False) -> None:
    c.add(f'<g transform="translate({x} {y}) scale({-scale if flip else scale} {scale})">')
    _poly(c, "-23,16 25,14 23,36 -25,36", "#F4F6F7")
    _poly(c, "-25,36 23,36 25,56 -23,56", "#E6EAED", "#D2D9DE")
    _poly(c, "25,14 28,30 25,56 23,36", "#CFD6DB")
    for cx, cy, r, fill in (
        (-12, 5, 14, "#5A8F4B"), (12, 5, 14, "#5A8F4B"), (-9, -5, 13.5, "#72A961"), (10, -6, 13.5, "#72A961"),
        (0, 1, 11, "#72A961"), (0, -20, 11.5, "#85BD75"),
    ):
        c.circle(cx, cy, r, fill=fill)
    c.add("</g>")


def _bench(c: SvgCanvas, x0: float, x1: float, y0: float, y1: float) -> None:
    light, dark, side = "#4A6E82", "#365467", "#2B4454"
    near = y0 > 570
    marks = [y0 + (y1 - y0) * f for f in ((0.24, 0.64, 0.82) if near else (0.17, 0.44, 0.79))]
    lean = 6 if (x0 + x1) / 2 < 786 else -6
    if lean > 0:
        _poly(c, f"{x1 - 3},{y0} {x1 + 3},{y0 + 14} {x1 - 3},{y1} {x1 - 7},{marks[1]}", side)
    else:
        _poly(c, f"{x0 + 3},{y0} {x0 - 3},{y0 + 14} {x0 + 3},{y1} {x0 + 7},{marks[1]}", side)
    _poly(c, f"{x0 + max(lean, 0)},{y0} {x1 + min(lean, 0)},{y0} {x1},{marks[0]} {x0},{marks[0]}", light)
    _poly(c, f"{x0},{marks[0]} {x1},{marks[0]} {x1 - 4},{marks[1]} {x0 + 4},{marks[1]}", dark)
    _poly(c, f"{x0 + 4},{marks[1]} {x1 - 4},{marks[1]} {x1 - 1},{marks[2]} {x0 + 1},{marks[2]}", light)
    _poly(c, f"{x0 + 1},{marks[2]} {x1 - 1},{marks[2]} {x1 - 4},{y1} {x0 + 4},{y1}", dark)
    for i in (1, 2, 3):
        x = x0 + (x1 - x0) * i / 4
        c.line(x + lean / 4, marks[1], x, marks[2], stroke=dark, stroke_w=1.4)


def _half_terminal(c: SvgCanvas) -> None:
    """Pillar and boarding door on one side of the room."""
    _poly(c, "249.5,68 282.5,68 279,86.5 247,86.5", "#F2F4F5", "#D5DCE0")
    _poly(c, "247,86.5 279,86.5 304,215 272.5,215", "#E2E7EA", "#D5DCE0")
    _poly(c, "282.5,68 279,86.5 304,215 306,196", "#CBD2D6")
    # Boarding door
    _poly(c, "496,95 599,95 605,197 506,197", "#B1CEDA")
    c.line(547.5, 96, 556.5, 197, stroke="#86A9B8", stroke_w=1.6)
    _poly(c, "480.5,108 496,108 507,210 491.5,210", "#E0E5E8", "#CBD2D6")
    _poly(c, "598,95 613,95 620,210 609,210", "#E0E5E8", "#CBD2D6")
    _poly(c, "479,82 613.5,82 613.5,96 479,96", "#EDF1F2", "#CBD2D6")
    _poly(c, "479.5,96 498,96 498,108.5 479,108.5", "#EDF1F2", "#CBD2D6")
    _poly(c, "598,96 613.5,96 614,108.5 598.5,108.5", "#EDF1F2", "#CBD2D6")


def _agent(c: SvgCanvas, x: float, y: float, shirt: str) -> None:
    c.add(f'<ellipse cx="{x}" cy="{y + 95}" rx="14.5" ry="4.5" fill="#C0D3D6"/>')
    c.rect(x - 7, y + 44, 14, 50, fill="#26344D", rx=3)
    c.rect(x - 10.5, y + 16, 21, 36, fill=shirt, rx=6)
    c.circle(x, y + 7.5, 7, fill="#B17E5F")


def _desk(c: SvgCanvas, x: float) -> None:
    _poly(c, f"{x + 1},203 {x + 84},203 {x + 85},233.5 {x},233.5", WHITE, "#CBD2D6")
    _poly(c, f"{x},233.5 {x + 85},233.5 {x + 84},272 {x + 2},272", "#E6EAED", "#CBD2D6")
    c.rect(x + 2, 208, 27, 24, fill="#26344D", rx=2)
    c.rect(x + 2, 208, 27, 14, fill="#323F54", rx=2)


def _callout(c: SvgCanvas, x: float, y: float, w: float, h: float) -> None:
    c.rect(x + 3, y + 6, w, h, fill=NAVY, rx=18, opacity=0.16)
    c.rect(x, y, w, h, fill=WHITE, stroke=NAVY, stroke_w=2.6, rx=18)


def _leader_dot(c: SvgCanvas, x: float, y: float, r: float = 5.0, fill: str = NAVY) -> None:
    c.circle(x, y, r, fill=fill, stroke=WHITE, stroke_w=2.2)


def build_02_envisioned_system() -> Path:
    """Native-vector redraw of the progress-report figure, showing Gate 4."""
    c = SvgCanvas(
        title="Envisioning our system",
        fit_below_title=True,
        aria_label=(
            "A passenger in a gate area points a phone at a Gate 4 sign. Vision detects and "
            "classifies signs, audio communicates sign information, and processing is on-device."
        ),
    )
    c.add_def('<clipPath id="scene"><rect x="20" y="55" width="1560" height="790"/></clipPath>')
    c.add_def(
        '<radialGradient id="beam" gradientUnits="userSpaceOnUse" cx="735" cy="527" r="290">'
        f'<stop offset="0" stop-color="{ORANGE}" stop-opacity="0.85"/>'
        f'<stop offset="0.45" stop-color="{ORANGE}" stop-opacity="0.45"/>'
        f'<stop offset="1" stop-color="{ORANGE}" stop-opacity="0.12"/></radialGradient>'
    )
    c.add('<g clip-path="url(#scene)">')

    # Floor, window wall, and ceiling edge
    c.rect(20, 55, 1560, 790, fill="#DCEEEB", rx=0)
    for i in range(-5, 8):
        c.line(786 + 102.3 * i, 197, 786.5 + 120.5 * i, 845, stroke="#C5E0DA", stroke_w=2)
    c.rect(20, 55, 1560, 133, fill="#D4E6EE", rx=0)
    for i in range(-1, 31):
        c.line(36 + 53.5 * i, 66, 68.5 + 51.3 * i, 189, stroke="#A5C2CE", stroke_w=4.2)
    c.rect(20, 97.5, 1560, 4, fill="#A5C2CE", rx=0)
    c.rect(20, 187, 1560, 10, fill="#97B6C2", rx=0)
    c.rect(20, 55, 1560, 9, fill="#467D80", rx=0)
    c.rect(20, 63, 1560, 5, fill="#549194", rx=0)

    _half_terminal(c)
    c.add(f'<g transform="matrix(-1 0 0 1 {MIRROR_X} 0)">')
    _half_terminal(c)
    c.add("</g>")
    _poly(c, "20,146 20,171 31,215 35,197", "#CBD2D6")
    _poly(c, "20,171 31,215 20,215", "#E2E7EA")
    _poly(c, "1575,70 1538.5,197 1541.5,215 1576,100", "#CBD2D6")
    _poly(c, "1576,90 1541.5,215 1580,215 1580,80", "#E2E7EA")
    _planter(c, 459, 220)
    _planter(c, 1313, 220, flip=True)
    _poly(c, "771,68 802,68 802,86.5 771,86.5", "#F2F4F5", "#D5DCE0")
    _poly(c, "771,86.5 802,86.5 802,215 771,215", "#E2E7EA", "#D5DCE0")
    _desk(c, 640)
    _desk(c, 1112)
    _agent(c, 615, 162, "#8FA3B6")
    _agent(c, 1083, 170, "#BBC6CE")

    for x0, x1, y0, y1 in (
        (-60, 92, 310, 375), (1401, 1548, 310, 375),
        (-90, 67, 442, 510), (334, 476, 442, 510), (1094, 1239, 442, 510), (1423, 1576, 442, 510),
        (521, 632, 556, 627), (1100, 1256, 583, 654), (-110, 40, 583, 654), (317, 467, 583, 654), (1446, 1600, 583, 654),
        (939, 1050, 672, 742), (299, 455, 735, 810), (1117, 1273, 735, 810), (1470, 1630, 735, 810),
    ):
        _bench(c, x0, x1, y0, y1)
    _planter(c, 130, 669, 1.14)
    _planter(c, 1016, 511, 1.07, flip=True)

    # Gate sign
    c.rect(838, 413, 49, 19, fill="#BFCBD1", rx=0)
    c.rect(860, 396, 6, 27, fill="#8793A0", rx=0)
    _poly(c, "794,272 941,272 934,397 794,397", NAVY)
    _poly(c, "794,272 941,272 940.6,279 794,279", "#2D3E61")
    c.rect(801, 284, 133, 24, fill=ORANGE, rx=3)
    c.text(868, 303, "GATE", size=20, weight=700, color=WHITE, anchor="middle", letter_spacing=1.6)
    c.text(867, 357, "4", size=52, weight=700, color=WHITE, anchor="middle")
    for y, w in ((369, 91), (379, 70), (389, 82)):
        c.line(814, y, 814 + w - 4, y, stroke=WHITE, stroke_w=4.4, opacity=0.4)
    c.add('<polygon points="735,527 785,269 950,405" fill="url(#beam)"/>')
    for x2, y2 in ((785, 269), (950, 405)):
        c.line(735, 527, x2, y2, stroke=ORANGE, stroke_w=1.6, dash="3 4", opacity=0.8)
    for d in ("M785 284 V269 H800", "M935 269 H950 V284", "M950 390 V405 H935", "M800 405 H785 V390"):
        c.add(f'<path d="{d}" fill="none" stroke="{ORANGE}" stroke-width="3"/>')

    # Passenger and suitcase
    skin, coat = "#C18D68", "#559295"
    c.add('<ellipse cx="686" cy="790" rx="55" ry="17" fill="#BCCFD3"/>')
    for x in (612, 632.5):
        c.line(x, 666, x, 710, stroke="#7D8790", stroke_w=4.6)
    c.rect(599, 710, 47, 71, fill=ORANGE, rx=7)
    c.rect(604, 716, 8, 59, fill="#CA6B31", rx=4)
    for x in (608, 636.5):
        c.circle(x, 785, 4.6, fill="#2F3D53")
    for x in (662.5, 688.5):
        c.rect(x, 674, 19.5, 109, fill="#26344D", rx=0)
    for x in (660, 687.5):
        c.rect(x, 781, 26, 11, fill="#F4F6F7", rx=5.5)
    c.add('<path d="M653 608 Q643 642 621 667" fill="none" stroke="#467D80" stroke-width="17" stroke-linecap="round"/>')
    c.rect(675.5, 576, 10.5, 18, fill=skin, rx=0)
    _poly(c, "646,601 661,588 696,588 712,601 708,678 648,678", coat)
    c.add(f'<path d="M702 598 L727 579 L735 549" fill="none" stroke="{coat}" stroke-width="16" stroke-linejoin="round"/>')
    c.rect(675.5, 584, 10.5, 7, fill=skin, rx=0)
    c.circle(680.5, 564, 17.2, fill=skin)
    c.add('<path d="M693.5 552 A17.5 17.5 0 1 0 664 568 L678 576.5 Q682 563 693.5 552 Z" fill="#281E19"/>')
    c.rect(653.5, 600, 44.5, 60, fill="#2F3D53", rx=10)
    c.rect(660, 634, 31.5, 18, fill="#26344D", rx=4)
    c.circle(734, 548, 7.6, fill=skin)
    c.add(f'<rect x="725" y="524" width="12" height="24" rx="2.5" fill="#9ADCF0" stroke="{NAVY}" stroke-width="1.8" transform="rotate(10 731 536)"/>')
    c.add("</g>")

    # Boarding gates label
    for x1, x2 in ((690, 551), (884, 1023)):
        c.line(x1, 133, x2, 138, stroke=NAVY, stroke_w=2.4)
        _leader_dot(c, x2, 138)
    c.rect(690, 111, 194, 40, fill=NAVY, stroke=WHITE, stroke_w=2.4, rx=8)
    c.text(787, 139, "Boarding gates", size=23.5, weight=700, color=WHITE, anchor="middle")

    # Audio callout, with its speech tail reaching the phone
    _callout(c, 313, 311, 387, 178)
    c.add(f'<polygon points="611,487 664,487 730,533" fill="{WHITE}"/>')
    c.line(612, 489.5, 728, 533, stroke=NAVY, stroke_w=2.4)
    c.line(665, 489.5, 728, 533, stroke=NAVY, stroke_w=2.4)
    c.icon_badge(354, 358, 22.5, "speaker", icon_scale=0.72)
    c.text(391, 352, "Audio", size=28, weight=700)
    c.text(391, 381, "Communicates sign information", size=20.5, color=SLATE)
    c.rect(331, 398, 350, 72, fill="#E9F4F1", rx=11)
    c.text(347, 428, "“Gate 4 is ahead and", size=24, weight=700)
    c.text(347, 457, "to your right.”", size=24, weight=700)

    _callout(c, 1035, 312, 351, 93)
    c.line(1034, 350, 952, 353.5, stroke=NAVY, stroke_w=2.4)
    _leader_dot(c, 952, 353.5)
    c.icon_badge(1076, 359, 22.5, "eye", icon_scale=0.66)
    c.text(1113, 353, "Vision", size=28, weight=700)
    c.text(1113, 382, "Detects and classifies signs", size=20.5, color=SLATE)

    _callout(c, 796, 559, 319, 141)
    c.line(795, 590, 737, 543, stroke=NAVY, stroke_w=2.4)
    c.circle(836, 605, 22.5, fill=ORANGE)
    c.add(f'<path d="M829.5 596 H842.5 V615 L836 609.5 L829.5 615 Z" fill="none" stroke="{WHITE}" stroke-width="2" stroke-linejoin="round"/>')
    c.text(874, 616, "On-device", size=31, weight=700)
    c.rect(813, 645, 172, 36, fill="#E9F4F1", stroke=TEAL, stroke_w=1.8, rx=18)
    c.icon("check", 836, 663, color=TEAL, scale=0.55, stroke_w=4)
    c.text(853, 670, "Saved: Gate 4", size=19.5, weight=700, color="#2F6B6B")

    _leader_dot(c, 730, 536, r=6.2, fill=ORANGE)
    _leader_dot(c, 737, 543)
    return c.save(OUT_DIR / "02_envisioned_system.svg")


def _input_card(c: SvgCanvas, x: float, y: float, icon_name: str, label: str) -> None:
    c.white_card(x, y, 124, 112, stroke=TEAL, stroke_w=2.2, rx=16)
    c.icon(icon_name, x + 62, y + 42, color=TEAL, scale=1.1)
    c.text(x + 62, y + 92, label, size=21, weight=700, color=NAVY, anchor="middle")


def build_03_architecture_families() -> Path:
    c = SvgCanvas(
        title="We chose task-specific modules over one unified model",
        fit_below_title=True,
        aria_label=(
            "Two architecture families. Approach 1 chains task-specific modules and is the one "
            "See2Hear adapts. Approach 2 uses one unified visual-language-reasoning model."
        ),
    )

    # Approach 1: chosen
    c.mint_panel(60, 70, 1480, 412, rx=28)
    c.rect(60, 70, 1480, 412, fill="none", stroke=ORANGE, stroke_w=4.0, rx=28)
    c.pill(800, 70, 330, 52, "See2Hear adapts this", fill=ORANGE, stroke=None, text_color=WHITE, size=23)
    c.circle(124, 252, 30, fill=ORANGE)
    c.text(124, 262, "1", size=28, weight=700, color=WHITE, anchor="middle")
    c.text(172, 246, "Task-specific", size=32, weight=700)
    c.text(172, 288, "modules", size=32, weight=700)
    c.line(394, 130, 394, 440, stroke=MINT_BORDER, stroke_w=3)

    _input_card(c, 424, 140, "camera", "Camera")
    _input_card(c, 424, 312, "mic", "Voice")
    c.dark_card(592, 150, 190, 92, title="Sign detector", title_size=23)
    c.dark_card(826, 150, 190, 92, title="Sign reader", title_size=23)
    c.dark_card(592, 322, 424, 92, title="Speech-to-text", title_size=23)
    c.dark_card(1076, 236, 180, 92, title="Reasoning", title_size=23)
    c.dark_card(1296, 236, 118, 92, title="Speech", title_size=23)
    c.polyline_arrow([(548, 196), (588, 196)], stroke_w=3.0)
    c.polyline_arrow([(782, 196), (822, 196)], stroke_w=3.0)
    c.polyline_arrow([(548, 368), (588, 368)], stroke_w=3.0)
    c.polyline_arrow([(1016, 196), (1046, 196), (1046, 266), (1072, 266)], stroke_w=3.0)
    c.polyline_arrow([(1016, 368), (1046, 368), (1046, 298), (1072, 298)], stroke_w=3.0)
    c.polyline_arrow([(1256, 282), (1292, 282)], stroke_w=3.0)
    c.polyline_arrow([(1414, 282), (1442, 282)], stroke_w=3.0)
    c.icon_badge(1480, 282, 36, "speaker", fill=ORANGE, icon_scale=1.2)

    # Approach 2: alternative
    c.mint_panel(60, 520, 1480, 310, rx=28)
    c.circle(124, 664, 30, fill=TEAL)
    c.text(124, 674, "2", size=28, weight=700, color=WHITE, anchor="middle")
    c.text(172, 658, "Unified", size=32, weight=700)
    c.text(172, 700, "model", size=32, weight=700)
    c.line(394, 560, 394, 790, stroke=MINT_BORDER, stroke_w=3)
    _input_card(c, 424, 548, "camera", "Camera")
    _input_card(c, 424, 690, "mic", "Voice")
    c.dark_card(
        592, 560, 822, 230, title="Visual-language-reasoning model",
        subtitle="One general model handles every step", accent=TEAL, title_size=34, sub_size=25,
    )
    c.polyline_arrow([(548, 604), (588, 604)], stroke_w=3.0)
    c.polyline_arrow([(548, 746), (588, 746)], stroke_w=3.0)
    c.polyline_arrow([(1414, 675), (1442, 675)], stroke_w=3.0)
    c.icon_badge(1480, 675, 36, "speaker", fill=TEAL, icon_scale=1.2)

    return c.save(OUT_DIR / "03_architecture_families.svg")


def build_all() -> list[Path]:
    return [
        build_00_title(),
        build_01_assistance_gap(),
        build_02_envisioned_system(),
        build_03_architecture_families(),
    ]


if __name__ == "__main__":
    for p in build_all():
        print("Built", p)
