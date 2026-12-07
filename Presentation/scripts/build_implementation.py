"""Generate Section 3 (Implementation Details — 8 slides) — icon-first, <= 20 words, synced to main."""

from __future__ import annotations

import json
from pathlib import Path

from svg_kit import (
    APP_BLUE,
    DIM_BORDER,
    DIM_FILL,
    DIM_TEXT,
    DIVIDER,
    MINT_BORDER,
    MUTED_ON_DARK,
    NAVY,
    ORANGE,
    ORANGE_BORDER,
    ORANGE_SOFT,
    SLATE,
    SVG_OUT,
    TEAL,
    TEAL_BORDER,
    TEAL_SOFT,
    WHITE,
    SvgCanvas,
)

OUT_DIR = SVG_OUT / "implementation"


def draw_content_recognition_badge(c: SvgCanvas, cx: float, cy: float) -> None:
    """A sign containing a gate digit and arrow, inside the model's orange badge."""
    c.circle(cx, cy, 26, fill=ORANGE)
    c.rect(cx - 18, cy - 13, 36, 26, fill="none", stroke=WHITE, stroke_w=2.2, rx=4)
    c.text(cx - 8, cy + 6, "3", size=17, weight=700, color=WHITE, anchor="middle")
    c.line(cx + 1, cy, cx + 12, cy, stroke=WHITE, stroke_w=2.2)
    c.line(cx + 8, cy - 4, cx + 12, cy, stroke=WHITE, stroke_w=2.2)
    c.line(cx + 8, cy + 4, cx + 12, cy, stroke=WHITE, stroke_w=2.2)


# ----------------------------------------------------------------------
# 01 — VISION (1/2): Bounding Boxes and Content Recognition
# ----------------------------------------------------------------------


def build_00_vision_two_track() -> Path:
    c = SvgCanvas(
        title="Vision Subsystem",
        aria_label=(
            "Camera frames pass through a YOLO11n bounding-box detector "
            "into MobileNetV3 content recognition for gate numbers and arrows, "
            "and Distance Net for Near, Medium, and Far estimates."
        ),
    )
    c.draw_zoom_breadcrumb(["vision"])

    # Fast Track & Slow Track panels
    c.mint_panel(366, 112, 408, 666, rx=26)
    c.pill(570, 158, 196, 40, "Localization", fill=TEAL, stroke=None, text_color=WHITE, size=17)

    c.rect(836, 112, 708, 666, fill=ORANGE_SOFT, stroke=ORANGE_BORDER, stroke_w=2.0, rx=26)
    c.pill(1190, 158, 252, 40, "Content Recognition", fill=ORANGE, stroke=None, text_color=WHITE, size=17)

    # Single camera input aligned with the detector.
    c.white_card(84, 412, 180, 124, stroke=TEAL, stroke_w=2.6, rx=20)
    c.icon_badge(174, 474, 34, "camera", fill=TEAL, icon_scale=1.2)
    c.polyline_arrow([(264, 474), (406, 474)], color=TEAL, stroke_w=3.6)

    # Unified Fast Track YOLO11n card
    dx, dy, dw, dh = 410, 336, 320, 276
    c.rect(dx, dy, dw, dh, fill=NAVY, rx=20)
    c.add(f'<path d="M{dx + 10:.1f} {dy:.1f} A10 10 0 0 0 {dx:.1f} {dy + 10:.1f} V{dy + dh - 10:.1f} A10 10 0 0 0 {dx + 10:.1f} {dy + dh:.1f} Z" fill="{TEAL}"/>')
    dcx = dx + dw / 2 + 4
    c.icon_badge(dcx, dy + 94, 32, "target", fill=TEAL, icon_scale=1.15)
    c.text(dcx, dy + 182, "YOLO11n", size=32, weight=700, color=WHITE, anchor="middle")

    # Branch from YOLO11n -> Slow Track
    c.polyline_arrow([(dx + dw, 474), (804, 474), (804, 324.5), (874, 324.5)], color=ORANGE, stroke_w=3.4, radius=16)
    c.polyline_arrow([(dx + dw, 474), (804, 474), (804, 619.5), (874, 619.5)], color=ORANGE, stroke_w=3.4, radius=16)

    # Top Slow Track: MobileNetV3 Readers
    c.rect(878, 212, 624, 225, fill=NAVY, rx=20)
    c.add(f'<path d="M888 212 A10 10 0 0 0 878 222 V427 A10 10 0 0 0 888 437 Z" fill="{ORANGE}"/>')
    draw_content_recognition_badge(c, 1070, 324.5)
    c.text(1230, 335.5, "MobileNetV3", size=32, weight=700, color=WHITE, anchor="middle")

    # Distance Net: centered icon and title.
    c.rect(878, 507, 624, 225, fill=NAVY, rx=20)
    c.add(f'<path d="M888 507 A10 10 0 0 0 878 517 V722 A10 10 0 0 0 888 732 Z" fill="{ORANGE}"/>')
    c.icon_badge(1070, 619.5, 26, "distance", fill=ORANGE, icon_scale=0.98)
    c.text(1230, 630.5, "Distance Net", size=32, weight=700, color=WHITE, anchor="middle")

    return c.save(OUT_DIR / "00_vision_two_track.svg")


def build_01_vision_two_track() -> Path:
    c = SvgCanvas(
        title="Vision Subsystem",
        aria_label=(
            "Camera frames pass through a YOLO11n bounding-box detector "
            "into MobileNetV3 content recognition for gate numbers and arrows, "
            "and Distance Net for Near, Medium, and Far estimates."
        ),
    )
    c.draw_zoom_breadcrumb(["vision"])

    # Fast Track & Slow Track panels
    c.mint_panel(366, 112, 408, 666, rx=26)
    c.pill(570, 158, 196, 40, "Localization", fill=TEAL, stroke=None, text_color=WHITE, size=17)

    c.rect(836, 112, 708, 666, fill=ORANGE_SOFT, stroke=ORANGE_BORDER, stroke_w=2.0, rx=26)
    c.pill(1190, 158, 252, 40, "Content Recognition", fill=ORANGE, stroke=None, text_color=WHITE, size=17)

    # Single camera input aligned with the detector.
    c.white_card(84, 412, 180, 124, stroke=TEAL, stroke_w=2.6, rx=20)
    c.icon_badge(174, 474, 34, "camera", fill=TEAL, icon_scale=1.2)
    c.polyline_arrow([(264, 474), (406, 474)], color=TEAL, stroke_w=3.6)

    # Unified Fast Track YOLO11n card
    dx, dy, dw, dh = 410, 336, 320, 276
    c.rect(dx, dy, dw, dh, fill=NAVY, rx=20)
    c.add(f'<path d="M{dx + 10:.1f} {dy:.1f} A10 10 0 0 0 {dx:.1f} {dy + 10:.1f} V{dy + dh - 10:.1f} A10 10 0 0 0 {dx + 10:.1f} {dy + dh:.1f} Z" fill="{TEAL}"/>')
    dcx = dx + dw / 2 + 4
    c.icon_badge(dcx, dy + 94, 32, "target", fill=TEAL, icon_scale=1.15)
    # Rounded per-model counts from deployed ONNX weights: 2.582M, 0.928–0.933M, 11,275.
    c.text(dcx, dy + 162, "YOLO11n", size=32, weight=700, color=WHITE, anchor="middle")
    c.text(dcx, dy + 194, "~2.6M", size=20, color=MUTED_ON_DARK, anchor="middle")
    c.line(dx + 30, dy + 208, dx + dw - 30, dy + 208, stroke=DIVIDER, stroke_w=1.4)
    c.text(dcx, dy + 230, "Output", size=16, color=MUTED_ON_DARK, anchor="middle")
    c.text(dcx, dy + 258, "Bounding Box", size=22, weight=700, color=WHITE, anchor="middle")

    # Branch from YOLO11n -> Slow Track
    c.polyline_arrow([(dx + dw, 474), (804, 474), (804, 324.5), (874, 324.5)], color=ORANGE, stroke_w=3.4, radius=16)
    c.polyline_arrow([(dx + dw, 474), (804, 474), (804, 619.5), (874, 619.5)], color=ORANGE, stroke_w=3.4, radius=16)

    # Top Slow Track: MobileNetV3 Readers
    c.rect(878, 212, 624, 225, fill=NAVY, rx=20)
    c.add(f'<path d="M888 212 A10 10 0 0 0 878 222 V427 A10 10 0 0 0 888 437 Z" fill="{ORANGE}"/>')
    draw_content_recognition_badge(c, 1070, 305.5)
    c.text(1230, 295.5, "MobileNetV3", size=32, weight=700, color=WHITE, anchor="middle")
    c.text(1230, 327.5, "~0.9M", size=20, color=MUTED_ON_DARK, anchor="middle")

    # Consistent output region below a subtle divider.
    c.line(908, 346, 1472, 346, stroke=DIVIDER, stroke_w=1.4)
    c.text(1190, 372, "Output", size=16, color=MUTED_ON_DARK, anchor="middle")
    c.text(1190, 405, "Gate # · Arrow Direction", size=22, weight=700, color=WHITE, anchor="middle")

    # Distance Net: icon and title centered above the three output classes.
    c.rect(878, 507, 624, 225, fill=NAVY, rx=20)
    c.add(f'<path d="M888 507 A10 10 0 0 0 878 517 V722 A10 10 0 0 0 888 732 Z" fill="{ORANGE}"/>')
    c.icon_badge(1070, 600.5, 26, "distance", fill=ORANGE, icon_scale=0.98)
    c.text(1230, 590.5, "Distance Net", size=32, weight=700, color=WHITE, anchor="middle")
    c.text(1230, 622.5, "~11K", size=20, color=MUTED_ON_DARK, anchor="middle")
    c.line(908, 641, 1472, 641, stroke=DIVIDER, stroke_w=1.4)
    c.text(1190, 667, "Output", size=16, color=MUTED_ON_DARK, anchor="middle")
    c.text(1190, 700, "Near · Medium · Far", size=22, weight=700, color=WHITE, anchor="middle")

    return c.save(OUT_DIR / "01_vision_two_track.svg")


# ----------------------------------------------------------------------
# 02 — VISION (2/2): Targeted Crops & 3-Cue Distance Fusion
# ----------------------------------------------------------------------


def build_02_vision_distance_and_reading() -> Path:
    c = SvgCanvas(
        title="Vision Subsystem",
        aria_label=(
            "Targeted crops read gate digits from the top two-thirds and arrows from destination rows, "
            "while three visual cues—Scene, Crop, and Scale—fuse in Distance Net into three distance bands."
        ),
    )
    c.draw_zoom_breadcrumb(["vision"])

    # Left Panel: CROPS
    c.mint_panel(55, 112, 525, 738, rx=26)
    c.pill(318, 158, 168, 40, "CROPS", fill=TEAL, stroke=None, text_color=WHITE, size=16.5)

    # Top example: Gate Display (Top 2/3 crop)
    c.white_card(90, 206, 455, 290, stroke=MINT_BORDER, stroke_w=2.0, rx=20)
    gx, gy, gw, gh = 128, 248, 206, 206
    c.rect(gx, gy, gw, gh, fill="#1B2A44", stroke=NAVY, stroke_w=2.4, rx=10)
    c.rect(gx + 10, gy + 10, gw - 20, 118, fill="#263B5E", rx=6)
    c.icon("plane", gx + 54, gy + 68, color=MUTED_ON_DARK, scale=1.1, stroke_w=2.4)
    c.text(gx + 140, gy + 88, "5", size=60, weight=700, color=WHITE, anchor="middle")
    c.rect(gx + 10, gy + 138, gw - 20, 56, fill="#142033", rx=6)
    c.line(gx + 24, gy + 158, gx + gw - 24, gy + 158, stroke=DIVIDER, stroke_w=4)
    c.line(gx + 24, gy + 176, gx + gw - 52, gy + 176, stroke=DIVIDER, stroke_w=4)
    c.rect(gx - 5, gy - 5, gw + 10, 140, fill="none", stroke=ORANGE, stroke_w=4.0, rx=10, dash="8 5")

    c.polyline_arrow([(344, 316), (390, 316)], color=ORANGE, stroke_w=3.4)
    c.pill(460, 296, 124, 42, "Top 2/3", fill=ORANGE_SOFT, stroke=ORANGE, text_color=ORANGE, size=18.5)
    c.text(460, 362, "1–6", size=34, weight=700, color=NAVY, anchor="middle")

    # Bottom example: Stacked Sign (icon-only rows)
    c.white_card(90, 530, 455, 286, stroke=MINT_BORDER, stroke_w=2.0, rx=20)
    sx, sy, sw = 122, 594, 248
    c.rect(sx, sy, sw, 60, fill="#2A3342", rx=6, opacity=0.4)
    c.circle(sx + 30, sy + 30, 14, fill=WHITE, opacity=0.55)
    c.icon("arrow_up", sx + 30, sy + 30, color="#2A3342", scale=0.55, stroke_w=3.0)
    c.icon("washroom", sx + 74, sy + 30, color=WHITE, scale=0.9, stroke_w=2.4)
    c.line(sx + 108, sy + 30, sx + 224, sy + 30, stroke=WHITE, stroke_w=6, opacity=0.45)

    r2y = sy + 68
    c.rect(sx, r2y, sw, 68, fill="#1E2530", rx=6)
    c.circle(sx + 34, r2y + 34, 16, fill=WHITE)
    c.icon("arrow_left", sx + 34, r2y + 34, color="#1E2530", scale=0.65, stroke_w=3.2)
    c.icon("restaurant", sx + 78, r2y + 34, color=WHITE, scale=0.95, stroke_w=2.4)
    c.line(sx + 114, r2y + 34, sx + 224, r2y + 34, stroke=WHITE, stroke_w=7)
    c.rect(sx - 5, r2y - 5, sw + 10, 78, fill="none", stroke=ORANGE, stroke_w=4.0, rx=9, dash="8 5")

    c.polyline_arrow([(380, r2y + 34), (420, r2y + 34)], color=ORANGE, stroke_w=3.4)
    c.text(478, r2y + 42, "← ↑ →", size=30, weight=700, color=ORANGE, anchor="middle")

    # Right Panel: 3-CUE FUSION
    c.mint_panel(614, 112, 931, 738, rx=26)
    c.pill(1080, 158, 224, 40, "3-CUE FUSION", fill=ORANGE, stroke=None, text_color=WHITE, size=16)

    cue_x = 656
    cue_w, cue_h = 274, 174

    # Cue 1: Scene
    y1 = 212
    c.white_card(cue_x, y1, cue_w, cue_h, stroke=TEAL, stroke_w=2.4, rx=18)
    tx, ty = cue_x + 22, y1 + 24
    c.rect(tx, ty, 78, 126, fill="#DCE6E4", stroke=TEAL, stroke_w=1.8, rx=8)
    c.rect(tx + 16, ty + 28, 46, 18, fill=NAVY, rx=3)
    c.add(f'<polygon points="{tx + 24:.1f},{ty + 84:.1f} {tx + 54:.1f},{ty + 84:.1f} {tx + 72:.1f},{ty + 124:.1f} {tx + 6:.1f},{ty + 124:.1f}" fill="#EFE9DD"/>')
    c.text(cue_x + 128, y1 + 96, "Scene", size=27, weight=700, color=NAVY, anchor="start")

    # Cue 2: Crop
    y2 = 416
    c.white_card(cue_x, y2, cue_w, cue_h, stroke=TEAL, stroke_w=2.4, rx=18)
    tx, ty = cue_x + 22, y2 + 44
    c.rect(tx, ty, 82, 86, fill="#1E2530", stroke=ORANGE, stroke_w=2.4, rx=8)
    c.circle(tx + 22, ty + 43, 10, fill=WHITE)
    c.icon("arrow_left", tx + 22, ty + 43, color="#1E2530", scale=0.4, stroke_w=3.0)
    c.line(tx + 40, ty + 38, tx + 72, ty + 38, stroke=WHITE, stroke_w=3.2)
    c.line(tx + 40, ty + 50, tx + 64, ty + 50, stroke=MUTED_ON_DARK, stroke_w=2.6)
    c.text(cue_x + 128, y2 + 96, "Crop", size=27, weight=700, color=NAVY, anchor="start")

    # Cue 3: Scale
    y3 = 620
    c.white_card(cue_x, y3, cue_w, cue_h, stroke=TEAL, stroke_w=2.4, rx=18)
    tx, ty = cue_x + 22, y3 + 24
    c.rect(tx, ty, 78, 126, fill=WHITE, stroke=TEAL_BORDER, stroke_w=1.8, rx=8)
    c.rect(tx + 18, ty + 34, 42, 34, fill=ORANGE_SOFT, stroke=ORANGE, stroke_w=2.4, rx=4)
    c.line(tx + 18, ty + 82, tx + 60, ty + 82, stroke=TEAL, stroke_w=2.4)
    c.line(tx + 68, ty + 34, tx + 68, ty + 68, stroke=TEAL, stroke_w=2.4)
    c.text(cue_x + 128, y3 + 96, "Scale", size=27, weight=700, color=NAVY, anchor="start")

    # Converging arrows -> Distance Net
    net_x, net_y, net_w, net_h = 1018, 408, 232, 190
    c.polyline_arrow([(cue_x + cue_w, y1 + cue_h / 2), (976, y1 + cue_h / 2), (976, 468), (net_x - 4, 468)], color=NAVY, stroke_w=3.0)
    c.polyline_arrow([(cue_x + cue_w, y2 + cue_h / 2), (net_x - 4, y2 + cue_h / 2)], color=NAVY, stroke_w=3.0)
    c.polyline_arrow([(cue_x + cue_w, y3 + cue_h / 2), (976, y3 + cue_h / 2), (976, 538), (net_x - 4, 538)], color=NAVY, stroke_w=3.0)

    c.rect(net_x, net_y, net_w, net_h, fill=NAVY, rx=20)
    c.add(f'<path d="M{net_x + 10:.1f} {net_y:.1f} A10 10 0 0 0 {net_x:.1f} {net_y + 10:.1f} V{net_y + net_h - 10:.1f} A10 10 0 0 0 {net_x + 10:.1f} {net_y + net_h:.1f} Z" fill="{ORANGE}"/>')
    c.icon_badge(net_x + net_w / 2 + 4, net_y + 62, 28, "distance", fill=ORANGE, icon_scale=1.05)
    c.text(net_x + net_w / 2 + 4, net_y + 138, "Distance Net", size=27, weight=700, color=WHITE, anchor="middle")

    # Output 3 distance bands
    bands = [
        ("<5 m", TEAL, 290),
        ("5–15 m", ORANGE, 456),
        (">15 m", NAVY, 622),
    ]
    for dist, col, by in bands:
        bh = 94
        bcy = by + bh / 2
        c.polyline_arrow([(net_x + net_w, 503), (1290, 503), (1290, bcy), (1324, bcy)], color=col, stroke_w=3.0)
        c.white_card(1328, by, 182, bh, stroke=col, stroke_w=2.8, rx=18)
        c.text(1419, bcy + 10, dist, size=29, weight=700, color=col, anchor="middle")

    return c.save(OUT_DIR / "02_vision_distance_and_reading.svg")


# ----------------------------------------------------------------------
# 03 — LANGUAGE (1/2): STT -> Fast Parser + Qwen3-0.6B + Multi-Turn
# ----------------------------------------------------------------------


def build_03_language_understanding() -> Path:
    c = SvgCanvas(
        title="Language Subsystem",
        aria_label=(
            "On-device STT routes through a fast rule-based Parser before falling back to "
            "Qwen3-0.6B (4-bit MLX), either outputting a validated request or clarifying via multi-turn dialogue."
        ),
    )
    c.draw_zoom_breadcrumb(["language"])

    # Top Pipeline Panel
    c.mint_panel(55, 112, 1490, 424, rx=28)

    # 1. STT
    c.white_card(106, 224, 210, 146, stroke=TEAL, stroke_w=2.6, rx=20)
    c.icon_badge(170, 297, 30, "mic", fill=TEAL, icon_scale=1.1)
    c.text(218, 307, "STT", size=30, weight=700, color=NAVY, anchor="start")

    # Split to Upper Fast-Path Parser vs Lower Qwen3-0.6B
    c.polyline_arrow([(316, 266), (392, 266), (392, 198), (470, 198)], color=TEAL, stroke_w=3.4, radius=14)
    c.polyline_arrow([(316, 326), (392, 326), (392, 356), (470, 356)], color=NAVY, stroke_w=3.4, radius=14)

    # Fast-Path Parser card
    c.white_card(474, 148, 412, 100, stroke=TEAL, stroke_w=2.8, rx=20)
    c.icon_badge(536, 198, 28, "bolt", fill=TEAL, icon_scale=1.05)
    c.text(588, 208, "Fast Parser", size=28, weight=700, color=NAVY, anchor="start")

    # Fallback Qwen3-0.6B card
    c.dark_card(
        474,
        282,
        412,
        148,
        title="Qwen3-0.6B",
        subtitle="4-bit MLX",
        accent=ORANGE,
        title_size=32,
        sub_size=21,
    )

    # Valid output card (upper right)
    c.polyline_arrow([(886, 198), (1096, 198)], color=TEAL, stroke_w=3.4)
    c.polyline_arrow([(886, 330), (990, 330), (990, 232), (1096, 232)], color=TEAL, stroke_w=3.4, radius=14)

    c.rect(1100, 148, 392, 136, fill=NAVY, rx=20)
    c.add(f'<path d="M1110 148 A10 10 0 0 0 1100 158 V274 A10 10 0 0 0 1110 284 Z" fill="{TEAL}"/>')
    c.text(1298, 194, "Valid", size=28, weight=700, color=WHITE, anchor="middle")
    c.icon_badge(1214, 244, 20, "washroom", fill=TEAL, icon_scale=0.76)
    c.icon_badge(1298, 244, 20, "restaurant", fill=TEAL, icon_scale=0.76)
    c.icon_badge(1382, 244, 20, "gate", fill=TEAL, icon_scale=0.76)

    # Clarify loop (lower right)
    c.polyline_arrow([(886, 384), (1096, 384)], color=ORANGE, stroke_w=3.4)
    c.white_card(1100, 332, 392, 102, stroke=ORANGE, stroke_w=2.6, rx=20)
    c.icon_badge(1164, 383, 28, "chat", fill=ORANGE, icon_scale=1.0)
    c.text(1218, 393, "Clarify", size=28, weight=700, color=ORANGE, anchor="start")

    # Dashed loop back to STT
    c.polyline_arrow(
        [(1296, 434), (1296, 496), (211, 496), (211, 374)],
        color=ORANGE,
        stroke_w=3.2,
        dash="9 6",
        radius=18,
    )

    # Bottom Multi-Turn Dialogue Strip
    c.rect(55, 574, 1490, 270, fill=ORANGE_SOFT, stroke=ORANGE_BORDER, stroke_w=1.8, rx=28)

    # 1. User: "I'm looking for gate [inaudible]"
    c.white_card(96, 636, 430, 148, stroke=TEAL, stroke_w=2.4, rx=20)
    c.icon_badge(148, 710, 26, "mic", fill=TEAL, icon_scale=0.95)
    c.text(194, 700, "“I’m looking for", size=25, weight=700, color=NAVY, anchor="start")
    c.add(
        f'<text x="194" y="734" font-family="Lato, sans-serif" font-size="25" font-weight="700" '
        f'fill="{NAVY}" text-anchor="start">gate '
        f'<tspan fill="{SLATE}" font-weight="400">[inaudible]</tspan>”</text>'
    )

    c.polyline_arrow([(526, 710), (576, 710)], color=ORANGE, stroke_w=3.4)

    # 2. See2Hear: "Which gate number?"
    c.white_card(580, 636, 320, 148, stroke=ORANGE, stroke_w=2.6, rx=20)
    c.icon_badge(632, 710, 26, "speaker", fill=ORANGE, icon_scale=0.95)
    c.text(676, 700, "“Which gate", size=26, weight=700, color=NAVY, anchor="start")
    c.text(676, 734, "number?”", size=26, weight=700, color=NAVY, anchor="start")

    c.polyline_arrow([(900, 710), (950, 710)], color=ORANGE, stroke_w=3.4)

    # 3. User: "5"
    c.white_card(954, 636, 186, 148, stroke=TEAL, stroke_w=2.4, rx=20)
    c.icon_badge(1006, 710, 26, "mic", fill=TEAL, icon_scale=0.95)
    c.text(1054, 721, "“5”", size=32, weight=700, color=NAVY, anchor="start")

    c.polyline_arrow([(1140, 710), (1192, 710)], color=TEAL, stroke_w=3.6)

    # 4. Confirmed Gate 5
    c.rect(1196, 636, 308, 148, fill=NAVY, rx=20)
    c.add(f'<path d="M1206 636 A10 10 0 0 0 1196 646 V774 A10 10 0 0 0 1206 784 Z" fill="{TEAL}"/>')
    c.icon_badge(1260, 710, 27, "check", fill=TEAL, icon_scale=1.0)
    c.text(1310, 721, "Gate 5", size=34, weight=700, color=WHITE, anchor="start")

    return c.save(OUT_DIR / "03_language_understanding.svg")


# ----------------------------------------------------------------------
# 04 — LANGUAGE (2/2): Deterministic Speech Templates -> On-Device TTS
# ----------------------------------------------------------------------


def build_04_language_feedback() -> Path:
    c = SvgCanvas(
        title="Language Subsystem",
        aria_label=(
            "Three deterministic speech templates—Searching, Recovery, and Verified—route directly "
            "to on-device TTS with no LLM generation at output."
        ),
    )
    c.draw_zoom_breadcrumb(["language"])
    c.mint_panel(55, 112, 1490, 738, rx=28)

    # Row 1: Searching
    y1 = 178
    c.white_card(106, y1, 820, 172, stroke=TEAL, stroke_w=2.6, rx=20)
    c.icon_badge(184, y1 + 86, 34, "search", fill=TEAL, icon_scale=1.15)
    c.text(252, y1 + 98, "“Looking for restaurant”", size=32, weight=700, color=NAVY, anchor="start")
    c.polyline_arrow([(926, y1 + 86), (1016, y1 + 86), (1016, 481), (1090, 481)], color=TEAL, stroke_w=3.4, radius=16)

    # Row 2: Recovery
    y2 = 395
    c.white_card(106, y2, 820, 172, stroke=ORANGE, stroke_w=2.6, rx=20)
    c.icon_badge(184, y2 + 86, 34, "retry", fill=ORANGE, icon_scale=1.15)
    c.text(252, y2 + 98, "“Gate 6 — pan”", size=32, weight=700, color=NAVY, anchor="start")
    c.polyline_arrow([(926, y2 + 86), (1090, 481)], color=ORANGE, stroke_w=3.4)

    # Row 3: Verified Result (Dark hero)
    y3 = 612
    c.rect(106, y3, 820, 172, fill=NAVY, rx=20)
    c.add(f'<path d="M116 {y3:.1f} A10 10 0 0 0 106 {y3 + 10:.1f} V{y3 + 162:.1f} A10 10 0 0 0 116 {y3 + 172:.1f} Z" fill="{ORANGE}"/>')
    c.icon_badge(184, y3 + 86, 34, "check", fill=ORANGE, icon_scale=1.15)
    c.text(252, y3 + 98, "“5–15 m · Left”", size=34, weight=700, color=WHITE, anchor="start")
    c.polyline_arrow([(926, y3 + 86), (1016, y3 + 86), (1016, 481), (1090, 481)], color=ORANGE, stroke_w=3.4, radius=16)

    # Right hero panel: TTS (No LLM) + 3 icon chips
    c.dark_card(
        1094,
        244,
        398,
        252,
        title="TTS",
        subtitle="No LLM",
        accent=ORANGE,
        title_size=40,
        sub_size=24,
    )
    c.icon_badge(1293, 244, 34, "speaker", fill=ORANGE, icon_scale=1.2)

    guarantees = [
        ("shield", "Grounded", TEAL, 548),
        ("speaker", "Ducking", TEAL, 620),
        ("tap", "Stop", ORANGE, 692),
    ]
    for gicon, gtext, gcol, gy in guarantees:
        c.white_card(1134, gy, 318, 54, stroke=gcol, stroke_w=2.4, rx=27)
        c.icon_badge(1168, gy + 27, 17, gicon, fill=gcol, icon_scale=0.68)
        c.text(1206, gy + 35, gtext, size=23, weight=700, color=NAVY, anchor="start")

    return c.save(OUT_DIR / "04_language_feedback.svg")


# ----------------------------------------------------------------------
# 05 — HAPTIC (1/1): Continuous Closeness Ramp (3% -> 75%) + High 100%
# ----------------------------------------------------------------------


def build_05_haptic_design() -> Path:
    c = SvgCanvas(
        title="Haptic Subsystem",
        aria_label=(
            "Apple Core Haptics runs a continuous 30 second looping buzz (with a 50 ms silent lead-in) "
            "that dynamically ramps from Off, through Guiding (3 to 75 percent intensity and 0.30 to 0.60 "
            "sharpness as the sign nears center), to High (100 percent intensity and 0.90 sharpness for 2 seconds)."
        ),
    )
    c.draw_zoom_breadcrumb(["haptic"])

    # Top Panel: OFF -> GUIDING (3–75% ramp) -> HIGH (100%)
    c.mint_panel(55, 112, 1490, 232, rx=26)
    c.text(104, 156, "Core Haptics", size=22, weight=700, color=TEAL, anchor="start")
    c.pill(1414, 148, 150, 38, "30 s loop", fill=WHITE, stroke=TEAL, text_color=NAVY, size=18)

    base_y = 296
    c.line(104, base_y, 1496, base_y, stroke=DIVIDER, stroke_w=2.2)

    # Phase 1: OFF
    c.line(120, base_y, 370, base_y, stroke=DIM_TEXT, stroke_w=5.0)
    c.text(245, 256, "OFF", size=20, weight=700, color=DIM_TEXT, anchor="middle")

    # Phase 2: GUIDING — 3 ascending Teal bars (3% -> 39% -> 75% closeness ramp!)
    c.rect(424, base_y - 96, 468, 96, fill=TEAL, rx=12, opacity=0.10)
    ramp_bars = [(452, 22, 0.55), (610, 50, 0.78), (768, 82, 1.0)]
    for bx, bh, op in ramp_bars:
        c.rect(bx, base_y - bh, 94, bh, fill=TEAL, rx=8, opacity=op)
    c.text(658, 186, "GUIDING  3–75%", size=20, weight=700, color=TEAL, anchor="middle")

    # Phase 3: HIGH (100%)
    c.rect(960, base_y - 108, 452, 108, fill=ORANGE, rx=12, opacity=0.10)
    for bx in [990, 1272]:
        c.rect(bx, base_y - 102, 104, 102, fill=ORANGE, rx=6)
    c.text(1186, 174, "HIGH  100%", size=20, weight=700, color=ORANGE, anchor="middle")

    # Bottom 3 Tactile Level Cards (icon + 1-word label + bold waveform + right icon cue)
    levels = [
        ("OFF", DIM_TEXT, DIM_FILL, DIM_BORDER, "off", "speaker", "", 374),
        ("GUIDING", TEAL, TEAL_SOFT, TEAL, "guiding", "target", "", 538),
        ("HIGH", ORANGE, NAVY, ORANGE, "high", "lock", "2s", 702),
    ]

    for tag, col, fill, stroke, kind, right_icon, right_txt, ly in levels:
        lh = 138
        cy = ly + lh / 2
        if kind == "high":
            c.rect(55, ly, 1490, lh, fill=NAVY, stroke=ORANGE, stroke_w=3.0, rx=22)
            c.add(
                f'<path d="M65 {ly:.1f} A10 10 0 0 0 55 {ly + 10:.1f} '
                f'V{ly + lh - 10:.1f} A10 10 0 0 0 65 {ly + lh:.1f} Z" fill="{ORANGE}"/>'
            )
        elif kind == "guiding":
            c.rect(55, ly, 1490, lh, fill=TEAL_SOFT, stroke=TEAL, stroke_w=3.0, rx=22)
            c.add(
                f'<path d="M65 {ly:.1f} A10 10 0 0 0 55 {ly + 10:.1f} '
                f'V{ly + lh - 10:.1f} A10 10 0 0 0 65 {ly + lh:.1f} Z" fill="{TEAL}"/>'
            )
        else:
            c.rect(55, ly, 1490, lh, fill=fill, stroke=stroke, stroke_w=2.2, rx=22)

        # Left level pill
        c.pill(192, cy, 198, 54, tag, fill=col if kind != "off" else "#DDE5E3", stroke=None, text_color=WHITE if kind != "off" else SLATE, size=22)

        # Center wide tactile waveform (x=348..1220)
        wx0, wx1 = 348, 1220
        if kind == "off":
            c.line(wx0, cy, wx1, cy, stroke=DIM_TEXT, stroke_w=4.4, dash="14 12")
        elif kind == "guiding":
            # 3 ascending wave bursts visualizing smooth closeness ramp
            pts = [f"M{wx0} {cy:.1f}"]
            amps = [16, 34, 52]
            for k, amp in enumerate(amps):
                sx = wx0 + 40 + k * 276
                c.rect(sx - 8, cy - amp - 8, 152, (amp + 8) * 2, fill=TEAL, rx=14, opacity=0.10 + k * 0.05)
                pts.append(
                    f"L{sx} {cy:.1f} "
                    f"Q{sx + 17} {cy - amp:.1f} {sx + 34} {cy:.1f} "
                    f"Q{sx + 51} {cy + amp:.1f} {sx + 68} {cy:.1f} "
                    f"Q{sx + 85} {cy - amp:.1f} {sx + 102} {cy:.1f} "
                    f"Q{sx + 119} {cy + amp:.1f} {sx + 136} {cy:.1f}"
                )
            pts.append(f"L{wx1} {cy:.1f}")
            c.add(f'<path d="{" ".join(pts)}" fill="none" stroke="{TEAL}" stroke-width="6.0" stroke-linecap="round" stroke-linejoin="round"/>')
        else:
            pts = [f"M{wx0} {cy:.1f}"]
            for k in range(3):
                sx = wx0 + 40 + k * 276
                c.rect(sx - 8, cy - 52, 152, 104, fill=ORANGE, rx=14, opacity=0.18)
                pts.append(
                    f"L{sx} {cy:.1f} L{sx + 19} {cy - 50:.1f} L{sx + 38} {cy + 50:.1f} "
                    f"L{sx + 57} {cy - 50:.1f} L{sx + 76} {cy + 50:.1f} "
                    f"L{sx + 95} {cy - 50:.1f} L{sx + 114} {cy + 46:.1f} L{sx + 136} {cy:.1f}"
                )
            pts.append(f"L{wx1} {cy:.1f}")
            c.add(f'<path d="{" ".join(pts)}" fill="none" stroke="{ORANGE}" stroke-width="6.0" stroke-linecap="round" stroke-linejoin="round"/>')

        # Right icon cue (plus "2s" on High)
        if right_txt:
            c.icon_badge(1344, cy, 30, right_icon, fill=ORANGE, icon_scale=1.08)
            c.text(1418, cy + 11, right_txt, size=32, weight=700, color=WHITE, anchor="middle")
        else:
            c.icon_badge(1390, cy, 32, right_icon, fill=col if kind != "off" else SLATE, icon_scale=1.15)

    return c.save(OUT_DIR / "05_haptic_design.svg")


# ----------------------------------------------------------------------
# 06 — ORCHESTRATION (1/2): 2 Consecutive Sightings + 2-Frame Agreement
# ----------------------------------------------------------------------


def build_06_orchestration_centering_voting() -> Path:
    c = SvgCanvas(
        title="Orchestration Subsystem",
        aria_label=(
            "Two consecutive centered sightings (t1, t2) inside the middle 24 percent zone "
            "lock the target and pause capture, followed by a parallel 2-second High haptic pulse "
            "and 2/2 agreement read on those 2 frames."
        ),
    )
    c.draw_zoom_breadcrumb(["orchestration"])

    # Left Panel: 1 · LOCK (2 consecutive sightings t1, t2)
    c.mint_panel(55, 112, 700, 738, rx=28)
    c.pill(405, 160, 210, 42, "1 · LOCK", fill=TEAL, stroke=None, text_color=WHITE, size=17)

    fx, fy, fw, fh = 115, 224, 580, 404
    c.white_card(fx, fy, fw, fh, stroke=NAVY, stroke_w=2.8, rx=20)
    c.line(fx + fw / 2, fy + 16, fx + fw / 2, fy + fh - 16, stroke=MINT_BORDER, stroke_w=1.8, dash="6 6")
    c.line(fx + 16, fy + fh / 2, fx + fw - 16, fy + fh / 2, stroke=MINT_BORDER, stroke_w=1.8, dash="6 6")

    zw, zh = 330, 214
    zx, zy = fx + (fw - zw) / 2, fy + (fh - zh) / 2
    c.rect(zx, zy, zw, zh, fill=ORANGE_SOFT, stroke=ORANGE, stroke_w=3.2, rx=14, dash="8 5")
    c.pill(fx + fw / 2, zy - 22, 92, 34, "24%", fill=ORANGE, stroke=None, text_color=WHITE, size=17)

    # 2 overlapping consecutive sighting boxes (t1, t2)
    bw, bh = 186, 68
    bcx, bcy = fx + fw / 2 - bw / 2, fy + fh / 2 - bh / 2

    x1, y1 = bcx - 28, bcy - 22
    c.rect(x1, y1, bw, bh, fill=TEAL, stroke=None, rx=9, opacity=0.18)
    c.rect(x1, y1, bw, bh, fill="none", stroke=TEAL, stroke_w=3.0, rx=9, dash="7 5")
    c.pill(x1 + 24, y1 - 16, 46, 26, "t1", fill=TEAL, stroke=None, text_color=WHITE, size=15)

    c.rect(bcx + 14, bcy + 12, bw, bh, fill=NAVY, stroke=ORANGE, stroke_w=3.4, rx=9)
    c.icon("arrow_left", bcx + 56, bcy + 12 + bh / 2, color=WHITE, scale=0.9, stroke_w=3.2)
    c.icon("restaurant", bcx + 108, bcy + 12 + bh / 2, color=WHITE, scale=0.95, stroke_w=2.4)
    c.line(bcx + 138, bcy + 12 + bh / 2, bcx + 184, bcy + 12 + bh / 2, stroke=MUTED_ON_DARK, stroke_w=6)
    c.pill(bcx + 14 + bw - 24, bcy + 12 + bh + 16, 46, 26, "t2", fill=ORANGE, stroke=None, text_color=WHITE, size=15)

    c.polyline_arrow([(405, 628), (405, 706)], color=ORANGE, stroke_w=3.8)
    c.rect(282, 716, 246, 64, fill=NAVY, stroke=ORANGE, stroke_w=2.8, rx=32)
    c.icon_badge(322, 748, 22, "lock", fill=ORANGE, icon_scale=0.82)
    c.text(426, 757, "2 Frames", size=24, weight=700, color=WHITE, anchor="middle")

    # Bridge arrow
    c.polyline_arrow([(755, 480), (836, 480)], color=ORANGE, stroke_w=4.2)

    # Right Panel: 2 · AGREE (Parallel High 2s + 2 large sighting tiles -> 2/2)
    c.rect(840, 112, 705, 738, fill=ORANGE_SOFT, stroke=ORANGE_BORDER, stroke_w=2.0, rx=28)
    c.pill(1192, 160, 220, 42, "2 · AGREE", fill=ORANGE, stroke=None, text_color=WHITE, size=17)

    # Parallel 2s High Pulse bar
    c.white_card(892, 230, 600, 88, stroke=ORANGE, stroke_w=2.6, rx=20)
    c.icon_badge(952, 274, 28, "vibrate", fill=ORANGE, icon_scale=0.95)
    c.text(1004, 284, "High · 2s", size=27, weight=700, color=NAVY, anchor="start")
    c.circle(1434, 274, 26, fill=ORANGE_SOFT, stroke=ORANGE, stroke_w=2.4)
    c.icon("parallel", 1434, 274, color=ORANGE, scale=1.0, stroke_w=2.6)

    # 2 large side-by-side frame tiles (#1, #2)
    tile_w, tile_h = 264, 184
    gap = 72
    start_x = 892
    tile_y = 368
    for idx in range(2):
        tx = start_x + idx * (tile_w + gap)
        c.rect(tx, tile_y, tile_w, tile_h, fill=NAVY, stroke=ORANGE, stroke_w=3.2, rx=18)
        c.text(tx + 34, tile_y + 38, f"#{idx + 1}", size=20, weight=700, color=ORANGE, anchor="start")
        c.icon_badge(tx + tile_w - 34, tile_y + 34, 16, "check", fill=TEAL, icon_scale=0.62)
        c.icon("arrow_left", tx + 92, tile_y + 114, color=WHITE, scale=1.65, stroke_w=3.4)
        c.icon("distance", tx + 178, tile_y + 114, color=TEAL, scale=1.45, stroke_w=2.8)
        c.line(tx + tile_w / 2, tile_y + tile_h, tx + tile_w / 2, 594, stroke=ORANGE, stroke_w=3.4)

    c.line(start_x + tile_w / 2, 594, start_x + tile_w + gap + tile_w / 2, 594, stroke=ORANGE, stroke_w=3.4)
    c.polyline_arrow([(1192, 594), (1192, 646)], color=ORANGE, stroke_w=3.8)

    # Hero verdict card: 2/2 · ← 5–15 m
    c.rect(932, 650, 520, 142, fill=NAVY, rx=20)
    c.add(f'<path d="M942 650 A10 10 0 0 0 932 660 V782 A10 10 0 0 0 942 792 Z" fill="{ORANGE}"/>')
    c.pill(1036, 721, 108, 48, "2/2", fill=ORANGE, stroke=None, text_color=WHITE, size=24)
    c.icon("arrow_left", 1152, 721, color=WHITE, scale=1.4, stroke_w=3.4)
    c.text(1312, 734, "5–15 m", size=40, weight=700, color=WHITE, anchor="middle")

    return c.save(OUT_DIR / "06_orchestration_centering_voting.svg")


# ----------------------------------------------------------------------
# 07 — ORCHESTRATION (2/2): Recovery Rows & Passenger 1-Button UI
# ----------------------------------------------------------------------


def build_07_orchestration_recovery_ui() -> Path:
    c = SvgCanvas(
        title="Orchestration Subsystem",
        aria_label=(
            "Orchestration handles Wrong Gate suppression, Blurry retries up to 3 times, "
            "and Lost Sign rescanning behind a single full-screen high-contrast Start button "
            "with VoiceOver and Auto-Stop."
        ),
    )
    c.draw_zoom_breadcrumb(["orchestration"])

    # Left Panel: RECOVERY
    c.mint_panel(55, 112, 865, 738, rx=28)
    c.pill(488, 160, 210, 42, "RECOVERY", fill=NAVY, stroke=None, text_color=WHITE, size=17)

    rows = [
        ("Wrong Gate", "cross", ORANGE, "Skip", 242),
        ("Blurry", "retry", ORANGE, "Retry ×3", 442),
        ("Lost Sign", "search", TEAL, "Rescan", 642),
    ]

    for trigger, icon_name, col, action, ry in rows:
        rh = 144
        cy = ry + rh / 2

        c.white_card(102, ry, 286, rh, stroke=col, stroke_w=2.6, rx=20)
        c.icon_badge(245, ry + 50, 28, icon_name, fill=col)
        c.text(245, ry + 116, trigger, size=25, weight=700, color=NAVY, anchor="middle")

        c.polyline_arrow([(388, cy), (470, cy)], color=col, stroke_w=3.8)
        c.dark_card(474, ry, 396, rh, title=action, accent=col, title_size=32)

    # Right Panel: 1-BUTTON UI
    c.mint_panel(960, 112, 585, 738, rx=28)
    c.pill(1252, 160, 210, 42, "1-BUTTON", fill=TEAL, stroke=None, text_color=WHITE, size=17)

    px, py, pw, ph = 1106, 214, 292, 466
    c.rect(px, py, pw, ph, fill=NAVY, stroke="#121B2D", stroke_w=3.0, rx=38, extra='filter="url(#soft-shadow)"')
    sx, sy, sw, sh = px + 11, py + 11, pw - 22, ph - 22
    c.rect(sx, sy, sw, sh, fill=APP_BLUE, rx=28)
    c.rect(sx + (sw - 84) / 2, sy + 10, 84, 18, fill="#0B101B", rx=9)
    c.text(sx + sw / 2, sy + 230, "Start", size=58, weight=700, color=WHITE, anchor="middle")
    c.pill(sx + sw / 2, sy + 368, 128, 40, ">7:1", fill=NAVY, stroke=WHITE, text_color=WHITE, size=20)

    # Bottom 2 accessibility cards
    c.white_card(1002, 712, 240, 96, stroke=TEAL, stroke_w=2.4, rx=18)
    c.icon_badge(1054, 760, 22, "speaker", fill=TEAL, icon_scale=0.82)
    c.text(1092, 769, "VoiceOver", size=22, weight=700, color=NAVY, anchor="start")

    c.white_card(1262, 712, 240, 96, stroke=ORANGE, stroke_w=2.4, rx=18)
    c.icon_badge(1312, 760, 22, "shield", fill=ORANGE, icon_scale=0.82)
    c.text(1348, 769, "Auto-Stop", size=22, weight=700, color=NAVY, anchor="start")

    return c.save(OUT_DIR / "07_orchestration_recovery_ui.svg")


# ----------------------------------------------------------------------
# 08 — ZOOM-OUT: Module-Level Comparison vs Existing Approaches
# ----------------------------------------------------------------------


def build_08_subsystem_comparison() -> Path:
    c = SvgCanvas(
        title="Subsystem Comparison",
        aria_label=(
            "Module-level comparison contrasting Existing Approaches with See2Hear across "
            "Vision (9 Models), Language (Parser + LLM), Haptic (Closeness Ramp), "
            "and Orchestration (2/2 Agree)."
        ),
    )
    c.draw_zoom_breadcrumb(["vision", "language", "haptic", "orchestration"])
    c.mint_panel(55, 112, 1490, 738, rx=28)

    c1_x = 166
    c2_x, c2_w = 290, 560
    c3_x, c3_w = 890, 616

    # Highlighted See2Hear column
    c.rect(c3_x - 3, 141, c3_w + 6, 680, fill="none", stroke=ORANGE, stroke_w=3.2, rx=25)
    c.rect(c3_x, 144, c3_w, 674, fill=NAVY, stroke=None, rx=22)
    c.add(
        f'<path d="M{c3_x + 11:.1f} 144 A11 11 0 0 0 {c3_x:.1f} 155 '
        f'V807 A11 11 0 0 0 {c3_x + 11:.1f} 818 Z" fill="{ORANGE}"/>'
    )

    # Column headers
    c.white_card(c2_x, 148, c2_w, 92, stroke=MINT_BORDER, stroke_w=2.0, rx=18)
    c.text(c2_x + c2_w / 2, 204, "Existing", size=30, weight=700, color=NAVY, anchor="middle")
    c.text(c3_x + c3_w / 2 + 4, 204, "See2Hear", size=34, weight=700, color=WHITE, anchor="middle")

    rows = [
        ("eye", "Generic OCR", "9 Models", 272),
        ("mic", "Fixed Rules", "Parser + LLM", 410),
        ("vibrate", "Basic Buzz", "Closeness Ramp", 548),
        ("hub", "1 Frame", "2/2 Agree", 686),
    ]

    for idx, (icon_name, existing_txt, s2h_txt, ry) in enumerate(rows):
        rh = 116
        cy = ry + rh / 2

        if idx > 0:
            c.line(c3_x + 28, ry - 11, c3_x + c3_w - 24, ry - 11, stroke=DIVIDER, stroke_w=1.5)

        # Left column: icon-only subsystem badge
        c.icon_badge(c1_x, cy, 34, icon_name, fill=TEAL, icon_scale=1.18)

        # Existing cell
        c.white_card(c2_x, ry, c2_w, rh, stroke=DIM_BORDER, stroke_w=1.8, rx=18)
        c.circle(c2_x + 48, cy, 12, fill="#DCE5E3", stroke=SLATE, stroke_w=2.2)
        c.text(c2_x + 86, cy + 10, existing_txt, size=28, weight=400, color=SLATE, anchor="start")

        # See2Hear cell
        c.icon_badge(c3_x + 62, cy, 22, "check", fill=ORANGE, icon_scale=0.8)
        c.text(c3_x + 108, cy + 10, s2h_txt, size=29, weight=700, color=WHITE, anchor="start")

    return c.save(OUT_DIR / "08_subsystem_comparison.svg")



def build_09_orchestration() -> Path:
    c = SvgCanvas(
        title="Orchestration Subsystem",
        aria_label=(
            "Main orchestration states, with startup and shutdown details omitted. Idle starts Listening. "
            "A query enters Speaking for the search announcement, then Searching. Two sightings enter Reading. "
            "Reading results enter Speaking, which either resumes Searching or returns to Listening. "
            "Listening and Speaking use Language. Searching and Reading use Vision and Haptics."
        ),
    )
    c.draw_zoom_breadcrumb(["orchestration"])

    # State transitions: solid arrows. Speaking is shared by announcements and results.
    c.polyline_arrow([(275, 290), (390, 290)], color=TEAL, stroke_w=3.4)
    c.text(321, 272, "Start", size=20, weight=700, color=TEAL, anchor="middle")
    c.polyline_arrow([(720, 290), (1130, 290)], color=TEAL, stroke_w=3.4)
    c.text(925, 272, "User Query", size=20, weight=700, color=TEAL, anchor="middle")
    c.polyline_arrow([(555, 380), (555, 560)], color=ORANGE, stroke_w=3.4)
    c.text(575, 480, "User Query", size=20, weight=700, color=SLATE)
    c.polyline_arrow([(1295, 380), (1295, 560)], color=ORANGE, stroke_w=3.4)
    c.text(1315, 480, "Sign", size=20, weight=700, color=SLATE)
    c.polyline_arrow([(1130, 650), (720, 650)], color=ORANGE, stroke_w=3.4)
    c.text(925, 631, "Result", size=20, weight=700, color=SLATE, anchor="middle")
    c.polyline_arrow([(720, 600), (1130, 340)], color=TEAL, stroke_w=3.4)
    c.pill(925, 470, 86, 36, "Retry", fill=WHITE, stroke=None, text_color=TEAL, size=19)
    c.polyline_arrow([(505, 560), (505, 380)], color=TEAL, stroke_w=3.2)
    c.text(485, 480, "Refine Query", size=19, weight=700, color=TEAL, anchor="end")

    c.white_card(65, 222, 210, 136, stroke=TEAL, stroke_w=2.4, rx=32)
    c.text(170, 302, "Idle", size=36, weight=700, color=NAVY, anchor="middle")

    # Compact subsystem badges are connected to each state's name; the legend decodes them once.
    for name, x, y, subsystems in (
        ("Listening", 390, 200, ("mic",)),
        ("Searching", 1130, 200, ("eye", "vibrate")),
        ("Speaking", 390, 560, ("mic",)),
        ("Reading", 1130, 560, ("eye", "vibrate")),
    ):
        c.rect(x, y, 330, 180, fill=NAVY, rx=32)
        cx = x + 165
        c.text(cx, y + 63, name, size=36, weight=700, color=WHITE, anchor="middle")
        for j, icon in enumerate(subsystems):
            bx = cx + (j - (len(subsystems) - 1) / 2) * 78
            c.line(cx, y + 82, bx, y + 104, stroke=DIVIDER, stroke_w=1.6, dash="3 4")
            c.icon_badge(bx, y + 130, 25, icon, fill=TEAL if icon == "mic" else ORANGE, icon_scale=0.95)

    # Subsystem legend, intentionally secondary to the five states.
    c.line(440, 800, 1410, 800, stroke=MINT_BORDER, stroke_w=1.4)
    for x, icon, label in ((555, "mic", "Language"), (880, "eye", "Vision"), (1205, "vibrate", "Haptics")):
        c.icon_badge(x - 65, 838, 20, icon, fill=TEAL if icon == "mic" else ORANGE, icon_scale=0.75)
        c.text(x - 30, 845, label, size=22, color=SLATE)

    return c.save(OUT_DIR / "09_orchestration.svg")


def build_10_visual_eval() -> Path:
    c = SvgCanvas(title="Evaluation: Vision", aria_label=(
        "Sign-presence confusion matrices on 100 held-out frames use percentages "
        "of each category's evaluated total: gate 91, restaurant 100, washroom 93. "
        "Rows are actual and columns predicted; localization is evaluated separately."
    ))
    c.white_card(55, 140, 1490, 700, stroke=MINT_BORDER, stroke_w=1.8, rx=26)
    c.text(90, 185, "Sign detection", size=28, weight=700, color=NAVY)
    c.text(1510, 183, "Rows: Actual · Columns: Predicted · % of category total",
           size=18, color=SLATE, anchor="end")
    # Sign-presence counts from vision_experiments/apple/vision-confusion-matrices.svg.
    # These differ from IoU-based localization TP/FN counts in evaluation.json.
    matrices = (("Gate", ((74, 1), (0, 16))),
                ("Restaurant", ((75, 1), (0, 24))),
                ("Washroom", ((27, 0), (7, 59))))
    for x, (name, matrix) in zip((90, 575, 1060), matrices):
        total = sum(map(sum, matrix))
        c.text(x + 272, 270, name, size=32, weight=700, color=NAVY, anchor="middle")
        accuracy = 100 * (matrix[0][0] + matrix[1][1]) / total
        c.pill(x + 272, 320, 220, 46, f"{accuracy:.1f}% accuracy",
               fill=NAVY, stroke=None, text_color=WHITE, size=21)
        gx, gy, cw, ch = x + 108, 415, 164, 164
        for j, label in enumerate(("Absent", "Present")):
            c.text(gx + j * cw + cw / 2, 392, label, size=22, color=SLATE, anchor="middle")
            c.text(gx - 14, gy + j * ch + ch / 2 + 8, label, size=22, color=SLATE, anchor="end")
        for row in range(2):
            for col in range(2):
                count = matrix[row][col]
                fill = TEAL if row == col else (ORANGE_SOFT if count else DIM_FILL)
                color = WHITE if row == col else (NAVY if count else DIM_TEXT)
                c.rect(gx + col * cw, gy + row * ch, cw - 3, ch - 3, fill=fill, rx=6)
                c.text(gx + col * cw + (cw - 3) / 2, gy + row * ch + (ch - 3) / 2 + 13,
                       f"{100 * count / total:.1f}%", size=38, weight=700, color=color, anchor="middle")
    return c.save(OUT_DIR / "10_visual_eval.svg")



def build_11_visual_eval() -> Path:
    c = SvgCanvas(title="Evaluation: Vision", aria_label=(
        "Sign reading and distance estimation on annotated sign boxes, using the Apple M5 Core ML "
        "confusion matrices. Rows are actual, columns predicted. Percentages use each matrix's full "
        "sample count. Arrow reading pools Restaurant and Washroom; distance pools all three categories. "
        "Gate reading shows None, 5, and 6 only. Dashes indicate no actual samples."
    ))
    c.mint_panel(55, 140, 1490, 700, rx=26)
    c.text(90, 181, "Rows: Actual · Columns: Predicted · % of total", size=18, color=SLATE)

    def matrix(x, name, labels, counts):
        grid_y, grid_height = 395, 328
        total = sum(map(sum, counts))
        accuracy = 100 * sum(counts[j][j] for j in range(len(labels))) / total
        c.text(x + 272, 253, name, size=28, weight=700, color=NAVY, anchor="middle")
        c.pill(x + 272, 301, 210, 44, f"{accuracy:.0f}% accuracy",
               fill=NAVY, stroke=None, text_color=WHITE, size=21)
        gx, cw, ch = x + 108, 328 / len(labels), grid_height / len(labels)
        for j, label in enumerate(labels):
            c.text(gx + (j + 0.5) * cw, grid_y - 14, label, size=18, color=SLATE, anchor="middle")
            c.text(gx - 12, grid_y + (j + 0.5) * ch + 6, label, size=18, color=SLATE, anchor="end")
        for row, values in enumerate(counts):
            empty = sum(values) == 0
            for col, count in enumerate(values):
                fill = DIM_FILL if empty or count == 0 else (TEAL if row == col else ORANGE_SOFT)
                color = DIM_TEXT if empty or count == 0 else (WHITE if row == col else NAVY)
                c.rect(gx + col * cw, grid_y + row * ch, cw - 3, ch - 3, fill=fill, rx=5)
                value = "—" if empty else f"{100 * count / total:.0f}%"
                c.text(gx + col * cw + (cw - 3) / 2, grid_y + row * ch + (ch - 3) / 2 + 8,
                       value, size=28, weight=700, color=color, anchor="middle")

    # Exact Apple/Core ML counts from vision_experiments/apple/vision-confusion-matrices.svg.
    # The washroom reader has a slightly different error distribution from Python/ONNX.
    reading = (
        ("Gate", ("None", "5", "6"), ((0, 0, 0), (3, 9, 0), (0, 0, 4))),
        ("Restaurant", ("None", "Left", "Right", "Fwd"), ((5, 2, 0, 0), (0, 17, 0, 0), (0, 0, 0, 0), (0, 0, 0, 0))),
        ("Washroom", ("None", "Left", "Right", "Fwd"), ((23, 1, 0, 3), (1, 18, 0, 3), (0, 0, 0, 0), (1, 0, 0, 16))),
    )
    distances = (
        ("Gate", ((0, 0, 0), (0, 8, 0), (0, 0, 8))),
        ("Restaurant", ((13, 0, 0), (6, 5, 0), (0, 0, 0))),
        ("Washroom", ((28, 0, 0), (12, 14, 2), (0, 1, 9))),
    )
    def pool(matrices):
        size = len(matrices[0])
        return tuple(tuple(sum(m[row][col] for m in matrices) for col in range(size)) for row in range(size))

    arrows = pool([entry[2] for entry in reading[1:]])
    distance = pool([entry[1] for entry in distances])
    matrix(90, "Gate # Reading", reading[0][1], reading[0][2])
    matrix(575, "Arrow Reading", reading[1][1], arrows)
    matrix(1060, "Distance Estimation", ("Near", "Medium", "Far"), distance)
    return c.save(OUT_DIR / "11_visual_eval.svg")


def build_all() -> list[Path]:
    return [
        build_00_vision_two_track(),
        build_01_vision_two_track(),
        build_02_vision_distance_and_reading(),
        build_03_language_understanding(),
        build_04_language_feedback(),
        build_05_haptic_design(),
        build_06_orchestration_centering_voting(),
        build_07_orchestration_recovery_ui(),
        build_08_subsystem_comparison(),
        build_09_orchestration(),
        build_10_visual_eval(),
        build_11_visual_eval(),
    ]


if __name__ == "__main__":
    for p in build_all():
        print("Built", p)
