"""Master reproducible builder for See2Hear unified LaTeX final report figures.

Generates 4 title-free, icon-first vector SVGs in `Report/svg/` and 3x PNGs in
`Report/png/`, strictly unified with the steel-blue (#4A6B82) / pale-slate
(#C5D0D8) / muted-terracotta (#B85D43) LaTeX dataset-distribution style and
Presentation/SKILL.md visual simplicity.

Usage:
    python3 Report/scripts/build_report_figures.py --png
"""

from __future__ import annotations

import argparse
import xml.etree.ElementTree as ET
from pathlib import Path

from academic_kit import (
    ARROW_GRAY,
    INK,
    INK_FAINT,
    INK_MUTED,
    PNG_OUT,
    REPO_ROOT,
    REPORT_ROOT,
    RULE,
    STEEL,
    STEEL_BORDER,
    STEEL_DARK,
    STEEL_PALE,
    STEEL_SOFT,
    SVG_OUT,
    TERRA,
    TERRA_BORDER,
    TERRA_SOFT,
    WHITE,
    ZERO_BG,
    ZERO_BORDER,
    AcademicCanvas,
    export_png,
    parse_viewbox,
)

FRAME_SWEEP = REPO_ROOT / "test_data" / "vision" / "frames" / "frame_000178.png"
FRAME_STOP = REPO_ROOT / "test_data" / "vision" / "frames" / "frame_000159.png"


# ----------------------------------------------------------------------
# 01 — System Architecture (Authentic LaTeX TikZ Block Diagram, Zero Title)
# ----------------------------------------------------------------------


def build_01_system_architecture() -> Path:
    c = AcademicCanvas(
        980,
        296,
        aria_label=(
            "See2Hear system architecture TikZ block diagram: Microphone feeds Language, "
            "Camera feeds Orchestration, Language and Vision exchange bidirectionally with "
            "Orchestration (including spoken TTS via Language), and Orchestration drives Haptic."
        ),
    )

    # Subtle dashed TikZ `fit` boundary enclosing the 4 software subsystems (no label)
    c.box(
        186,
        16,
        778,
        264,
        fill="#FAFBFD",
        stroke=STEEL_BORDER,
        stroke_w=1.15,
        rx=4,
        dash="5 4",
    )

    # External Hardware I/O (left of dashed TikZ boundary)
    c.box(16, 46, 138, 52, fill=WHITE, stroke=INK_MUTED, stroke_w=1.2, rx=3)
    c.icon("mic", 40, 72, color=STEEL_DARK, scale=0.60, stroke_w=1.9)
    c.text(58, 77, "Microphone", size=14, weight=700, color=INK, anchor="start")

    c.box(16, 206, 138, 52, fill=WHITE, stroke=INK_MUTED, stroke_w=1.2, rx=3)
    c.icon("camera", 40, 232, color=STEEL_DARK, scale=0.58, stroke_w=1.9)
    c.text(60, 237, "Camera", size=14, weight=700, color=INK, anchor="start")

    # Left column inside dashed boundary: Language & Vision
    c.box(220, 42, 178, 60, fill=STEEL_SOFT, stroke=STEEL, stroke_w=1.3, rx=3)
    c.text(309, 78, "Language", size=16.5, weight=700, color=INK, anchor="middle")

    c.box(220, 132, 178, 60, fill=STEEL_SOFT, stroke=STEEL, stroke_w=1.3, rx=3)
    c.text(309, 168, "Vision", size=16.5, weight=700, color=INK, anchor="middle")

    # Center: Orchestration
    ox, oy, ow, oh = 478, 42, 196, 212
    c.box(ox, oy, ow, oh, fill=STEEL, stroke=STEEL_DARK, stroke_w=1.4, rx=3)
    c.text(ox + ow / 2, oy + oh / 2 + 6, "Orchestration", size=17.5, weight=700, color=WHITE, anchor="middle")

    # Right: Haptic (vertically centered with Orchestration)
    c.box(754, 118, 178, 60, fill=STEEL_SOFT, stroke=STEEL, stroke_w=1.3, rx=3)
    c.text(843, 154, "Haptic", size=16.5, weight=700, color=INK, anchor="middle")

    # Crisp orthogonal TikZ connectors + small italic edge labels
    # Microphone -> Language
    c.polyline_arrow([(154, 72), (217, 72)], color=STEEL_DARK, stroke_w=1.5)
    c.text(185, 63, "audio", size=11.5, italic=True, color=INK_MUTED, anchor="middle")
    # Language <-> Orchestration (query ->, speech <-)
    c.polyline_arrow([(398, 58), (475, 58)], color=STEEL_DARK, stroke_w=1.5)
    c.text(436, 49, "query", size=11.5, italic=True, color=INK_MUTED, anchor="middle")
    c.polyline_arrow([(478, 86), (401, 86)], color=STEEL_DARK, stroke_w=1.5)
    c.text(439, 101, "speech", size=11.5, italic=True, color=INK_MUTED, anchor="middle")
    # Orchestration <-> Vision (frame <-, result ->)
    c.polyline_arrow([(478, 148), (401, 148)], color=STEEL_DARK, stroke_w=1.5)
    c.text(439, 139, "frame", size=11.5, italic=True, color=INK_MUTED, anchor="middle")
    c.polyline_arrow([(398, 176), (475, 176)], color=STEEL_DARK, stroke_w=1.5)
    c.text(436, 191, "result", size=11.5, italic=True, color=INK_MUTED, anchor="middle")
    # Camera -> Orchestration (clean bottom bus below Vision)
    c.polyline_arrow([(154, 232), (475, 232)], color=STEEL_DARK, stroke_w=1.5)
    c.text(309, 223, "camera frames", size=11.5, italic=True, color=INK_MUTED, anchor="middle")
    # Orchestration -> Haptic
    c.polyline_arrow([(674, 148), (751, 148)], color=STEEL_DARK, stroke_w=1.5)
    c.text(712, 139, "pulse", size=11.5, italic=True, color=INK_MUTED, anchor="middle")

    return c.save(SVG_OUT / "01_system_architecture.svg")


# ----------------------------------------------------------------------
# 02 — Simplified 2x2 Four-Step Flow (Human<->Robot, Sweep, Read, Robot TTS)
# ----------------------------------------------------------------------


def _draw_phone(c: AcademicCanvas, x: float, y: float, w: float, h: float) -> tuple[float, float, float, float]:
    c.rect(x, y, w, h, fill=STEEL_DARK, stroke=INK, stroke_w=1.3, rx=16)
    pad = 5.5
    sx, sy, sw, sh = x + pad, y + pad, w - 2 * pad, h - 2 * pad
    c.rect(sx, sy, sw, sh, fill="#0F172A", rx=11.5)
    return sx, sy, sw, sh


def _draw_notch(c: AcademicCanvas, sx: float, sy: float, sw: float) -> None:
    nw, nh = sw * 0.30, 8
    c.rect(sx + (sw - nw) / 2, sy + 5, nw, nh, fill="#0B1120", rx=4)


def _draw_ripples(c: AcademicCanvas, px: float, py: float, pw: float, ph: float, color: str, strong: bool) -> None:
    cy = py + ph * 0.48
    specs = (
        [(9, 26, 2.1, 0.95), (18, 40, 1.7, 0.72), (26, 52, 1.3, 0.45)]
        if strong
        else [(9, 20, 1.6, 0.85), (17, 32, 1.3, 0.50)]
    )
    for dist, hh, sw, op in specs:
        lx, rx = px - dist, px + pw + dist
        c.add(
            f'<path d="M{lx:.1f} {cy - hh:.1f} Q{lx - 9:.1f} {cy:.1f} {lx:.1f} {cy + hh:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="{sw:.1f}" stroke-linecap="round" opacity="{op:.2f}"/>'
        )
        c.add(
            f'<path d="M{rx:.1f} {cy - hh:.1f} Q{rx + 9:.1f} {cy:.1f} {rx:.1f} {cy + hh:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="{sw:.1f}" stroke-linecap="round" opacity="{op:.2f}"/>'
        )


def _draw_reticle(c: AcademicCanvas, cx: float, cy: float, rw: float, rh: float, color: str, locked: bool) -> None:
    x0, y0, x1, y1 = cx - rw / 2, cy - rh / 2, cx + rw / 2, cy + rh / 2
    arm = 10.0
    sw = 2.0 if locked else 1.5
    c.add(
        f'<path d="M{x0:.1f} {y0 + arm:.1f} V{y0:.1f} H{x0 + arm:.1f} '
        f'M{x1 - arm:.1f} {y0:.1f} H{x1:.1f} V{y0 + arm:.1f} '
        f'M{x0:.1f} {y1 - arm:.1f} V{y1:.1f} H{x0 + arm:.1f} '
        f'M{x1 - arm:.1f} {y1:.1f} H{x1:.1f} V{y1 - arm:.1f}" '
        f'fill="none" stroke="{color}" stroke-width="{sw:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def _draw_waveform(
    c: AcademicCanvas,
    x0: float,
    cy: float,
    heights: tuple[float, ...],
    color: str,
    spacing: float = 7.0,
    bar_w: float = 3.2,
) -> None:
    for i, h in enumerate(heights):
        x = x0 + i * spacing
        c.rect(x - bar_w / 2, cy - h / 2, bar_w, h, fill=color, rx=bar_w / 2)


def build_02_user_interaction_4step() -> Path:
    c = AcademicCanvas(
        1160,
        356,
        aria_label=(
            "Word-free four-step horizontal visual workflow from left to right: "
            "(a) Human and assistant robot voice conversation confirming restaurant target; "
            "(b) Phone sweeping across overhead airport signage with guiding haptic ramp; "
            "(c) Phone centered and held steady for 2 seconds reading left arrow and under 5 meters; "
            "(d) Haptics off and assistant robot speaking verified guidance."
        ),
    )

    pw_card, ph_card = 260, 304
    xs = (16, 304, 592, 880)
    sub_labels = ("(a)", "(b)", "(c)", "(d)")

    for i, (x, sub) in enumerate(zip(xs, sub_labels)):
        c.box(x, 14, pw_card, ph_card, fill=WHITE, stroke=STEEL_BORDER, stroke_w=1.25, rx=6)
        c.text(x + pw_card / 2, 342, sub, size=14.5, color=INK, anchor="middle")
        if i < 3:
            ax0 = x + pw_card + 4
            ax1 = xs[i + 1] - 6
            c.polyline_arrow([(ax0, 166), (ax1, 166)], color=ARROW_GRAY, stroke_w=1.6)

    # ---- Step (a): Human <-> Robot Visual Conversation (Zero Words) ----
    c.draw_human(68, 96, scale=0.88)
    for d, hh, op in ((34, 10, 0.80), (41, 16, 0.45)):
        ax = 68 + d
        c.add(f'<path d="M{ax:.1f} {96 - hh:.1f} Q{ax + 5:.1f} 96 {ax:.1f} {96 + hh:.1f}" fill="none" stroke="{STEEL}" stroke-width="1.5" stroke-linecap="round" opacity="{op:.2f}"/>')

    c.box(118, 62, 140, 68, fill=STEEL_SOFT, stroke=STEEL_BORDER, stroke_w=1.25, rx=10)
    c.icon("mic", 142, 96, color=STEEL_DARK, scale=0.72, stroke_w=1.9)
    _draw_waveform(c, 166, 96, (8, 18, 26, 14, 22, 10), color=STEEL, spacing=7.5, bar_w=3.0)
    c.circle(234, 96, 15, fill=WHITE, stroke=STEEL_BORDER, stroke_w=1.1)
    c.icon("restaurant", 234, 96, color=STEEL_DARK, scale=0.62, stroke_w=1.8)

    c.polyline_arrow([(146, 140), (146, 184)], color=STEEL, stroke_w=1.55)

    c.box(34, 190, 140, 74, fill=STEEL, stroke=STEEL_DARK, stroke_w=1.3, rx=10)
    c.circle(74, 227, 17, fill=WHITE, stroke=STEEL_DARK, stroke_w=1.1)
    c.icon("check", 74, 227, color=STEEL_DARK, scale=0.76, stroke_w=2.2)
    c.circle(130, 227, 17, fill=STEEL_DARK, stroke=STEEL_PALE, stroke_w=1.1)
    c.icon("restaurant", 130, 227, color=WHITE, scale=0.72, stroke_w=1.8)

    for d, hh, op in ((34, 10, 0.85), (41, 16, 0.48)):
        rx = 224 - d
        c.add(f'<path d="M{rx:.1f} {227 - hh:.1f} Q{rx - 5:.1f} 227 {rx:.1f} {227 + hh:.1f}" fill="none" stroke="{STEEL}" stroke-width="1.5" stroke-linecap="round" opacity="{op:.2f}"/>')
    c.draw_robot(224, 227, scale=0.88, speaking=True)

    # ---- Step (b): Phone Sweeping + Guiding Haptic Ramp (Zero Words) ----
    cx_b = xs[1] + pw_card / 2
    px_b, py_b, pw_ph, ph_ph = cx_b - 54, 62, 108, 176
    c.add(
        f'<path d="M{px_b + 6:.1f} 48 Q{cx_b:.1f} 28 {px_b + pw_ph - 6:.1f} 48" '
        f'fill="none" stroke="{STEEL}" stroke-width="1.6" stroke-linecap="round" '
        f'marker-end="url(#arrow-steel)"/>'
    )
    c.circle(cx_b, 38, 4.2, fill=STEEL, stroke=WHITE, stroke_w=1.1)

    _draw_ripples(c, px_b, py_b, pw_ph, ph_ph, color=STEEL, strong=False)
    sx, sy, sw, sh = _draw_phone(c, px_b, py_b, pw_ph, ph_ph)
    sc_b = sw / 1080.0
    img_h_b = 1920.0 * sc_b
    img_y_b = sy + (sh - img_h_b) / 2.0
    c.embed_image(FRAME_SWEEP, sx, sy, sw, sh, rx=11.5, img_x=sx, img_y=img_y_b, img_w=sw, img_h=img_h_b)
    _draw_notch(c, sx, sy, sw)
    bx = sx + 464 * sc_b
    by = img_y_b + 505 * sc_b
    bw = (1033 - 464) * sc_b
    bh = (605 - 505) * sc_b
    c.rect(bx - 1.5, by - 1.5, bw + 3, bh + 3, fill="none", stroke="#8EC0DB", stroke_w=2.0, rx=2.5)
    _draw_reticle(c, sx + sw / 2, sy + sh / 2 + 4, sw * 0.38, sh * 0.24, color=WHITE, locked=False)

    c.box(cx_b - 86, 254, 172, 46, fill=STEEL_SOFT, stroke=STEEL_BORDER, stroke_w=1.2, rx=8)
    c.icon("vibrate", cx_b - 52, 277, color=STEEL_DARK, scale=0.72, stroke_w=1.85)
    for idx, (bh_bar, op) in enumerate(((8, 0.35), (14, 0.55), (20, 0.78), (26, 1.0))):
        c.rect(cx_b - 14 + idx * 20, 290 - bh_bar, 12, bh_bar, fill=STEEL, rx=2.5, opacity=op)

    # ---- Step (c): Center & Reading on the Phone (Symbolic, Zero Prose) ----
    cx_c = xs[2] + pw_card / 2
    px_c, py_c = cx_c - 54, 62
    c.box(cx_c - 40, 28, 80, 24, fill=TERRA_SOFT, stroke=TERRA_BORDER, stroke_w=1.15, rx=12)
    c.icon("lock", cx_c - 18, 40, color=TERRA, scale=0.48, stroke_w=2.1)
    c.text(cx_c + 10, 44.5, "2 s", size=12.5, weight=700, color=TERRA, anchor="middle")

    _draw_ripples(c, px_c, py_c, pw_ph, ph_ph, color=TERRA, strong=True)
    sx, sy, sw, sh = _draw_phone(c, px_c, py_c, pw_ph, ph_ph)
    sc_c = 0.145
    img_w_c = 1080.0 * sc_c
    img_h_c = 1920.0 * sc_c
    img_x_c = sx + sw / 2.0 - 525.5 * sc_c
    img_y_c = sy + sh / 2.0 - 608.0 * sc_c
    c.embed_image(FRAME_STOP, sx, sy, sw, sh, rx=11.5, img_x=img_x_c, img_y=img_y_c, img_w=img_w_c, img_h=img_h_c)
    _draw_notch(c, sx, sy, sw)
    bx_c = img_x_c + 266 * sc_c
    by_c = img_y_c + 567 * sc_c
    bw_c = (785 - 266) * sc_c
    bh_c = (649 - 567) * sc_c
    _draw_reticle(c, sx + sw / 2, sy + sh / 2, max(bw_c + 12, sw * 0.64), max(bh_c + 18, sh * 0.22), color=TERRA, locked=True)
    c.rect(bx_c - 1.5, by_c - 1.5, bw_c + 3, bh_c + 3, fill="none", stroke="#E89A7E", stroke_w=2.0, rx=2.5)

    c.box(cx_c - 92, 254, 184, 46, fill=STEEL, stroke=STEEL_DARK, stroke_w=1.25, rx=8)
    c.box(cx_c - 80, 264, 74, 26, fill=WHITE, stroke=STEEL_DARK, stroke_w=0.9, rx=13)
    c.icon("arrow_left", cx_c - 54, 277, color=STEEL_DARK, scale=0.58, stroke_w=2.2)
    c.icon("check", cx_c - 26, 277, color=STEEL, scale=0.48, stroke_w=2.3)

    c.box(cx_c + 4, 264, 78, 26, fill=WHITE, stroke=STEEL_DARK, stroke_w=0.9, rx=13)
    c.text(cx_c + 34, 281.5, "< 5 m", size=12, weight=700, color=STEEL_DARK, anchor="middle")
    c.icon("check", cx_c + 68, 277, color=STEEL, scale=0.46, stroke_w=2.3)

    # ---- Step (d): Spoken Feedback from Robot (Visual + Symbols, Zero Prose) ----
    cx_d = xs[3] + pw_card / 2
    ix, iy, iw, ih = xs[3] + 20, 32, 166, 62
    sc_d = iw / 640.0
    c.embed_image(
        FRAME_STOP,
        ix,
        iy,
        iw,
        ih,
        rx=5,
        img_x=ix - 210 * sc_d,
        img_y=iy - 472 * sc_d,
        img_w=1080 * sc_d,
        img_h=1920 * sc_d,
        border_stroke=RULE,
        border_w=1.0,
    )
    rx_box = ix + (266 - 210) * sc_d
    ry_box = iy + (567 - 472) * sc_d
    rw_box = (785 - 266) * sc_d
    rh_box = (649 - 567) * sc_d
    c.rect(rx_box, ry_box, rw_box, rh_box, fill="none", stroke=TERRA, stroke_w=2.0, rx=2.5)

    c.circle(xs[3] + 220, 63, 21, fill=ZERO_BG, stroke=RULE, stroke_w=1.15)
    c.icon("vibrate_off", xs[3] + 220, 63, color=INK_MUTED, scale=0.72, stroke_w=1.9)

    c.polyline_arrow([(cx_d, 102), (cx_d, 134)], color=TERRA, stroke_w=1.55)

    c.draw_robot(cx_d, 174, scale=0.92, speaking=True)
    for r_ring, op in ((34, 0.55), (41, 0.28)):
        c.circle(cx_d, 174, r_ring, fill="none", stroke=TERRA, stroke_w=1.4, opacity=op)

    c.box(xs[3] + 18, 232, 224, 68, fill=TERRA_SOFT, stroke=TERRA_BORDER, stroke_w=1.3, rx=10)
    c.circle(xs[3] + 44, 266, 15, fill=WHITE, stroke=TERRA_BORDER, stroke_w=1.1)
    c.icon("speaker", xs[3] + 44, 266, color=TERRA, scale=0.65, stroke_w=1.9)
    _draw_waveform(c, xs[3] + 72, 266, (9, 20, 28, 16, 22), color=TERRA, spacing=7.0, bar_w=3.0)

    c.circle(xs[3] + 128, 266, 14, fill=WHITE, stroke=TERRA_BORDER, stroke_w=1.0)
    c.icon("restaurant", xs[3] + 128, 266, color=STEEL_DARK, scale=0.56, stroke_w=1.8)
    c.circle(xs[3] + 162, 266, 14, fill=WHITE, stroke=TERRA_BORDER, stroke_w=1.0)
    c.icon("arrow_left", xs[3] + 162, 266, color=TERRA, scale=0.56, stroke_w=2.2)
    c.box(xs[3] + 182, 253, 50, 26, fill=WHITE, stroke=TERRA_BORDER, stroke_w=1.0, rx=13)
    c.text(xs[3] + 207, 270.5, "< 5 m", size=11.5, weight=700, color=INK, anchor="middle")

    return c.save(SVG_OUT / "02_user_interaction_4step.svg")


# ----------------------------------------------------------------------
# 03a — Vision Evaluation: Sign-Presence Confusion Matrices (Zero Title)
# ----------------------------------------------------------------------


def build_03a_vision_detection_cm() -> Path:
    c = AcademicCanvas(
        1040,
        252,
        aria_label=(
            "Sign-presence confusion matrices for Gate, Restaurant, and Washroom. "
            "Rows are actual, columns predicted."
        ),
    )

    matrices = (
        ("Gate", ((74, 1), (0, 16))),
        ("Restaurant", ((75, 1), (0, 24))),
        ("Washroom", ((27, 0), (7, 59))),
    )

    cw, ch = 96, 76
    gy = 82
    gxs = (120, 458, 796)

    for gx, (name, mat) in zip(gxs, matrices):
        tn, fp = mat[0]
        fn, tp = mat[1]
        total = tn + fp + fn + tp
        cx = gx + cw

        c.text(cx, 26, name, size=18, weight=700, color=INK, anchor="middle")
        c.text(cx, 50, "Predicted", size=12.5, italic=True, color=INK_MUTED, anchor="middle")
        for j, lbl in enumerate(("Absent", "Present")):
            c.text(gx + (j + 0.5) * cw, 72, lbl, size=13.5, color=INK, anchor="middle")
            c.text(gx - 10, gy + (j + 0.5) * ch + 5, lbl, size=13.5, color=INK, anchor="end")

        c.text(gx - 72, gy + ch, "Actual", size=12.5, italic=True, color=INK_MUTED, anchor="middle", rotate=-90)

        for r in range(2):
            for col in range(2):
                cnt = mat[r][col]
                pct = 100.0 * cnt / total
                if r == col:
                    fill, stroke, txt_col, sub_col = STEEL, STEEL_DARK, WHITE, "#DCE6EE"
                elif cnt > 0:
                    fill, stroke, txt_col, sub_col = TERRA_SOFT, TERRA, TERRA, TERRA
                else:
                    fill, stroke, txt_col, sub_col = ZERO_BG, ZERO_BORDER, INK_FAINT, INK_FAINT
                rx_cell = gx + col * cw + 1.5
                ry_cell = gy + r * ch + 1.5
                c.rect(rx_cell, ry_cell, cw - 3, ch - 3, fill=fill, stroke=stroke, stroke_w=0.9, rx=4)
                c.text(rx_cell + (cw - 3) / 2, ry_cell + 38, f"{pct:.1f}%", size=18.5, weight=700, color=txt_col, anchor="middle")
                c.text(rx_cell + (cw - 3) / 2, ry_cell + 58, f"({cnt})", size=12.5, color=sub_col, anchor="middle")

    return c.save(SVG_OUT / "03a_vision_detection_cm.svg")


# ----------------------------------------------------------------------
# 03b — Vision Evaluation: Content Recognition Confusion Matrices
# ----------------------------------------------------------------------


def build_03b_vision_content_cm() -> Path:
    c = AcademicCanvas(
        1160,
        322,
        aria_label=(
            "Sign reading and distance estimation confusion matrices for Gate number reading, "
            "Arrow reading, and Distance estimation. Rows are actual, columns predicted."
        ),
    )

    reading = (
        ("Gate # Reading", ("None", "5", "6"), ((0, 0, 0), (3, 9, 0), (0, 0, 4))),
        ("Restaurant", ("None", "Left", "Right", "Fwd"), ((5, 2, 0, 0), (0, 17, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0))),
        ("Washroom", ("None", "Left", "Right", "Fwd"), ((23, 1, 0, 3), (1, 18, 0, 3), (0, 0, 0, 0), (1, 0, 0, 16))),
    )
    distances = (
        ((0, 0, 0), (0, 8, 0), (0, 0, 8)),
        ((13, 0, 0), (6, 5, 0), (0, 0, 0)),
        ((28, 0, 0), (12, 14, 2), (0, 1, 9)),
    )

    def pool(mats: tuple[tuple[tuple[int, ...], ...], ...]) -> tuple[tuple[int, ...], ...]:
        sz = len(mats[0])
        return tuple(tuple(sum(m[r][k] for m in mats) for k in range(sz)) for r in range(sz))

    arrows = pool((reading[1][2], reading[2][2]))
    dist_pooled = pool(distances)

    specs = (
        ("Gate # Reading", ("None", "5", "6"), reading[0][2], 96, 76, 66),
        ("Arrow Reading", ("None", "Left", "Right", "Fwd"), arrows, 444, 68, 56),
        ("Distance Estimation", ("Near", "Med.", "Far"), dist_pooled, 858, 76, 66),
    )

    grid_top = 82
    for title, labels, counts, gx, cw, ch in specs:
        k = len(labels)
        total = sum(map(sum, counts))
        grid_w = k * cw
        grid_h = k * ch
        cx = gx + grid_w / 2
        gy = grid_top + (224 - grid_h) / 2

        c.text(cx, 26, title, size=18, weight=700, color=INK, anchor="middle")
        c.text(cx, gy - 32, "Predicted", size=12.5, italic=True, color=INK_MUTED, anchor="middle")
        for j, lbl in enumerate(labels):
            c.text(gx + (j + 0.5) * cw, gy - 10, lbl, size=13.5, color=INK, anchor="middle")
            c.text(gx - 10, gy + (j + 0.5) * ch + 5, lbl, size=13.5, color=INK, anchor="end")

        c.text(gx - 64, gy + grid_h / 2, "Actual", size=12.5, italic=True, color=INK_MUTED, anchor="middle", rotate=-90)

        for r, row_vals in enumerate(counts):
            empty_row = sum(row_vals) == 0
            for col, cnt in enumerate(row_vals):
                if empty_row or cnt == 0:
                    fill, stroke, txt_col, sub_col = ZERO_BG, ZERO_BORDER, INK_FAINT, INK_FAINT
                elif r == col:
                    fill, stroke, txt_col, sub_col = STEEL, STEEL_DARK, WHITE, "#DCE6EE"
                else:
                    fill, stroke, txt_col, sub_col = TERRA_SOFT, TERRA, TERRA, TERRA
                rx_cell = gx + col * cw + 1.5
                ry_cell = gy + r * ch + 1.5
                c.rect(rx_cell, ry_cell, cw - 3, ch - 3, fill=fill, stroke=stroke, stroke_w=0.9, rx=4)
                if empty_row:
                    c.text(rx_cell + (cw - 3) / 2, ry_cell + (ch - 3) / 2 + 5, "—", size=16, color=INK_FAINT, anchor="middle")
                else:
                    pct = 100.0 * cnt / total
                    c.text(
                        rx_cell + (cw - 3) / 2,
                        ry_cell + (ch - 3) * 0.48 + 2,
                        f"{pct:.0f}%",
                        size=16 if k == 3 else 15,
                        weight=700,
                        color=txt_col,
                        anchor="middle",
                    )
                    c.text(
                        rx_cell + (cw - 3) / 2,
                        ry_cell + (ch - 3) * 0.78 + 2,
                        f"({cnt})",
                        size=11.5,
                        color=sub_col,
                        anchor="middle",
                    )

    return c.save(SVG_OUT / "03b_vision_content_cm.svg")


# ----------------------------------------------------------------------
# 04 — Dataset Distribution (Tight Boxed Panels, Equal Scale, Consistent 0%)
# ----------------------------------------------------------------------


def _draw_bar_pair(
    c: AcademicCanvas,
    x0: float,
    y_center: float,
    span: float,
    train_pct: float,
    test_pct: float,
    bar_h: float = 9.5,
    gap: float = 1.5,
) -> None:
    y_tr = y_center - bar_h - gap / 2.0
    y_te = y_center + gap / 2.0

    # Train bar (#4A6B82 solid steel blue) or consistent terracotta 0% marker
    w_tr = span * (train_pct / 100.0)
    if train_pct > 0.0:
        c.rect(x0, y_tr, max(w_tr, 1.5), bar_h, fill=STEEL, stroke=STEEL_DARK, stroke_w=0.5, rx=1.1)
        c.text(x0 + w_tr + 4.5, y_tr + bar_h - 1.1, f"{train_pct:.0f}%", size=10.0, color=STEEL_DARK, anchor="start")
    else:
        c.rect(x0, y_tr, 2.8, bar_h, fill=TERRA, rx=0.7)
        c.text(x0 + 6.5, y_tr + bar_h - 1.1, "0%", size=10.0, weight=700, color=TERRA, anchor="start")

    # Test bar (#C5D0D8 pale blue-gray) or consistent terracotta 0% marker
    w_te = span * (test_pct / 100.0)
    if test_pct > 0.0:
        c.rect(x0, y_te, max(w_te, 1.5), bar_h, fill=STEEL_PALE, stroke="#7B8E9C", stroke_w=0.8, rx=1.1)
        c.text(x0 + w_te + 4.5, y_te + bar_h - 1.1, f"{test_pct:.0f}%", size=10.0, color=INK_MUTED, anchor="start")
    else:
        c.rect(x0, y_te, 2.8, bar_h, fill=TERRA, rx=0.7)
        c.text(x0 + 6.5, y_te + bar_h - 1.1, "0%", size=10.0, weight=700, color=TERRA, anchor="start")


def build_04_dataset_distribution() -> Path:
    c = AcademicCanvas(
        1040,
        518,
        aria_label=(
            "Dataset label distribution in three framed panels (a) Arrow direction, "
            "(b) Gate number, and (c) Distance comparing Train and Test positive frames (%) "
            "on identical 0 to 100 percent scales, with consistent 0 percent markers."
        ),
    )

    # Top centered legend (Train / Test / 0%)
    ly = 16
    c.rect(386, ly, 22, 11, fill=STEEL, stroke=STEEL_DARK, stroke_w=0.5, rx=1.1)
    c.text(416, ly + 9.8, "Train", size=14.5, color=INK, anchor="start")
    c.rect(492, ly, 22, 11, fill=STEEL_PALE, stroke="#7B8E9C", stroke_w=0.8, rx=1.1)
    c.text(522, ly + 9.8, "Test", size=14.5, color=INK, anchor="start")
    c.rect(592, ly + 0.5, 3.6, 10, fill=TERRA, rx=0.7)
    c.text(603, ly + 9.8, "0% (absent)", size=14.5, color=TERRA, anchor="start")

    # 3 equal-width, tightly framed panel boxes with identical 0-100% axis span
    bw, bh, by = 324.0, 410.0, 44.0
    span = 200.0
    grid_top = 92.0
    grid_bot = 424.0
    panel_specs = (
        ("Arrow direction", "(a)", 18.0),
        ("Gate number", "(b)", 358.0),
        ("Distance", "(c)", 698.0),
    )

    for title, sub_lbl, bx in panel_specs:
        c.box(bx, by, bw, bh, fill=WHITE, stroke=STEEL_BORDER, stroke_w=1.15, rx=6)
        c.text(bx + bw / 2.0, by + 24, title, size=15.5, weight=700, color=INK, anchor="middle")
        c.line(bx + 12, by + 35, bx + bw - 12, by + 35, stroke=RULE, stroke_w=0.85)

        x0 = bx + 80.0
        for frac, tick in ((0.0, "0%"), (0.25, ""), (0.5, "50%"), (0.75, ""), (1.0, "100%")):
            gx = x0 + span * frac
            if frac == 0.0:
                c.line(gx, grid_top, gx, grid_bot, stroke="#94A3B8", stroke_w=1.0)
            elif tick:
                c.line(gx, grid_top, gx, grid_bot, stroke="#E4E9EF", stroke_w=0.85)
            else:
                c.line(gx, grid_top, gx, grid_bot, stroke="#EEF2F6", stroke_w=0.75, dash="3 3")
            if tick:
                c.text(gx, grid_bot + 19, tick, size=12.5, color=INK_MUTED, anchor="middle")

        # Subfigure label (a), (b), (c) centered outside the bottom of each bounding box
        c.text(bx + bw / 2.0, by + bh + 23, sub_lbl, size=14.5, color=INK, anchor="middle")

    # ---- Panel (a): Arrow direction ----
    bx_a = panel_specs[0][2]
    x0_a = bx_a + 80.0
    c.text(x0_a, 108, "Restaurant", size=14.0, italic=True, color=INK, anchor="start")
    rest_arrows = (
        ("Left", 57.9, 70.83),
        ("Right", 18.3, 0.0),
        ("Straight", 0.0, 0.0),
        ("None", 23.8, 29.17),
    )
    for i, (lbl, tr, te) in enumerate(rest_arrows):
        yc = 132 + i * 31
        c.text(x0_a - 8, yc + 4, lbl, size=13.2, color=INK, anchor="end")
        _draw_bar_pair(c, x0_a, yc, span, tr, te)

    c.line(bx_a + 14, 249, bx_a + bw - 14, 249, stroke="#E2E8F0", stroke_w=0.85)
    c.text(x0_a, 270, "Washroom", size=14.0, italic=True, color=INK, anchor="start")
    wash_arrows = (
        ("Left", 38.8, 33.33),
        ("Right", 11.3, 0.0),
        ("Straight", 28.3, 25.76),
        ("None", 21.6, 40.91),
    )
    for i, (lbl, tr, te) in enumerate(wash_arrows):
        yc = 294 + i * 31
        c.text(x0_a - 8, yc + 4, lbl, size=13.2, color=INK, anchor="end")
        _draw_bar_pair(c, x0_a, yc, span, tr, te)

    # ---- Panel (b): Gate number ----
    bx_b = panel_specs[1][2]
    x0_b = bx_b + 80.0
    gate_nums = (
        ("Gate 1", 21.5, 0.0),
        ("Gate 2", 10.2, 0.0),
        ("Gate 3", 5.8, 0.0),
        ("Gate 4", 4.1, 0.0),
        ("Gate 5", 46.2, 75.0),
        ("Gate 6", 12.2, 25.0),
    )
    for i, (lbl, tr, te) in enumerate(gate_nums):
        yc = 128 + i * 52
        c.text(x0_b - 8, yc + 4, lbl, size=13.2, color=INK, anchor="end")
        _draw_bar_pair(c, x0_b, yc, span, tr, te)

    # ---- Panel (c): Distance ----
    bx_c = panel_specs[2][2]
    x0_c = bx_c + 80.0
    dist_groups = (
        ("Gate", 108, (("Near", 0.0, 0.0), ("Medium", 63.7, 50.0), ("Far", 36.3, 50.0))),
        ("Restaurant", 221, (("Near", 80.9, 54.17), ("Medium", 4.3, 45.83), ("Far", 14.8, 0.0))),
        ("Washroom", 334, (("Near", 56.8, 42.42), ("Medium", 31.2, 42.42), ("Far", 12.0, 15.15))),
    )
    for idx, (gname, gy_hdr, rows) in enumerate(dist_groups):
        if idx > 0:
            c.line(bx_c + 14, gy_hdr - 18, bx_c + bw - 14, gy_hdr - 18, stroke="#E2E8F0", stroke_w=0.85)
        c.text(x0_c, gy_hdr, gname, size=14.0, italic=True, color=INK, anchor="start")
        for i, (lbl, tr, te) in enumerate(rows):
            yc = gy_hdr + 22 + i * 26.5
            c.text(x0_c - 8, yc + 4, lbl, size=13.2, color=INK, anchor="end")
            _draw_bar_pair(c, x0_c, yc, span, tr, te)

    # Shared bottom x-axis label
    c.text(520, 504, "Positive frames (%)", size=15.0, color=INK_MUTED, anchor="middle")

    return c.save(SVG_OUT / "04_dataset_distribution.svg")


# ----------------------------------------------------------------------
# Validation & Master CLI
# ----------------------------------------------------------------------


def validate_academic_svg(path: Path) -> tuple[int, int]:
    raw = path.read_text(encoding="utf-8")
    ET.fromstring(raw)
    if 'data-role="slide-title"' in raw:
        raise ValueError(f"{path}: unexpected presentation slide-title header found")
    return parse_viewbox(path)


def build_all() -> list[Path]:
    return [
        build_01_system_architecture(),
        build_02_user_interaction_4step(),
        build_03a_vision_detection_cm(),
        build_03b_vision_content_cm(),
        build_04_dataset_distribution(),
    ]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build unified LaTeX-aligned academic SVGs and 3x PNGs in Report/."
    )
    parser.add_argument(
        "--png",
        action="store_true",
        help="Rasterize every SVG to Report/png/ via headless Chrome.",
    )
    parser.add_argument(
        "--scale",
        type=float,
        default=3.0,
        help="Device scale factor for PNG export (default: 3.0 for 300+ DPI print quality).",
    )
    args = parser.parse_args()

    paths = build_all()
    print(f"Generated {len(paths)} unified LaTeX-aligned academic SVGs in Report/svg/:\n")
    for path in paths:
        w, h = validate_academic_svg(path)
        rel = path.relative_to(REPORT_ROOT)
        kb = path.stat().st_size / 1024.0
        print(f"  {str(rel):<36}  viewBox={w}x{h:<4}  ({kb:>6.1f} KB)")

    if args.png:
        print(f"\nRendering {len(paths)} PNGs to Report/png/ ({args.scale:g}x)...")
        for path in paths:
            png_path = (PNG_OUT / path.name).with_suffix(".png")
            export_png(path, png_path, scale=args.scale)
        print(f"Rendered {len(paths)} PNGs successfully.")


if __name__ == "__main__":
    main()
