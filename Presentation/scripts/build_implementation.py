"""Generate Section 3 (Implementation Details — 8 slides) — v2 tightened."""

from __future__ import annotations

from pathlib import Path

from svg_kit import (
    APP_BLUE,
    DIM_BORDER,
    DIM_FILL,
    DIM_TEXT,
    DIVIDER,
    MINT_BG,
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


# ----------------------------------------------------------------------
# 01 — VISION (1/2): 3x3 = 9 Core ML Models (Shared Column Headers!)
# ----------------------------------------------------------------------


def build_01_vision_two_track() -> Path:
    c = SvgCanvas(
        aria_label=(
            "Nine on-device Core ML models: Gate, Restaurant, and Washroom queries route through "
            "a fast YOLO11n Detector (3 category models) into slow MobileNetV3 Readers (gate digits "
            "and arrows) and a Distance Net (3 category models)."
        )
    )
    c.draw_zoom_breadcrumb(["vision"])

    # Fast Track & Slow Track panels
    c.mint_panel(410, 112, 392, 666, rx=26)
    c.pill(606, 158, 260, 40, "FAST  ·  EVERY FRAME", fill=TEAL, stroke=None, text_color=WHITE, size=15.5)

    c.rect(862, 112, 682, 666, fill=ORANGE_SOFT, stroke=ORANGE_BORDER, stroke_w=2.0, rx=26)
    c.pill(1203, 158, 290, 40, "SLOW  ·  ONCE CENTERED", fill=ORANGE, stroke=None, text_color=WHITE, size=15.5)

    # Left: 3 destination category cards converging into ONE unified YOLO11n Detector node
    rows = [
        ("Gate", "gate", 232),
        ("Restaurant", "restaurant", 412),
        ("Washroom", "washroom", 592),
    ]
    for label, icon_name, ry in rows:
        rh = 124
        cy = ry + rh / 2
        c.white_card(58, ry, 276, rh, stroke=TEAL, stroke_w=2.4, rx=18)
        c.icon_badge(122, cy, 30, icon_name, fill=TEAL)
        c.text(170, cy + 9, label, size=26, weight=700, color=NAVY, anchor="start")
        c.line(334, cy, 376, cy, stroke=TEAL, stroke_w=3.2)

    # Merge spine from all 3 categories -> single YOLO11n Detector node
    c.line(376, 294, 376, 654, stroke=TEAL, stroke_w=3.2)
    c.polyline_arrow([(376, 474), (442, 474)], color=TEAL, stroke_w=3.4)

    # Single unified Fast Track YOLO11n Detector card
    dx, dy, dw, dh = 446, 334, 320, 280
    c.rect(dx, dy, dw, dh, fill=NAVY, rx=20)
    c.add(f'<path d="M{dx + 10:.1f} {dy:.1f} A10 10 0 0 0 {dx:.1f} {dy + 10:.1f} V{dy + dh - 10:.1f} A10 10 0 0 0 {dx + 10:.1f} {dy + dh:.1f} Z" fill="{TEAL}"/>')
    dcx = dx + dw / 2 + 4
    c.icon_badge(dcx, dy + 68, 30, "target", fill=TEAL)
    c.text(dcx, dy + 138, "YOLO11n", size=30, weight=700, color=WHITE, anchor="middle")
    c.text(dcx, dy + 174, "Sign Detector", size=22, weight=400, color=MUTED_ON_DARK, anchor="middle")
    c.pill(dcx, dy + 228, 224, 38, "3 category models", fill="#2A3A59", stroke=TEAL, text_color=WHITE, size=17)

    # Branch from YOLO11n -> Slow Track (Top: MobileNetV3 Readers; Bottom: Distance Net)
    c.polyline_arrow([(dx + dw, 474), (828, 474), (828, 358), (898, 358)], color=ORANGE, stroke_w=3.4, radius=16)
    c.polyline_arrow([(dx + dw, 474), (828, 474), (828, 636), (898, 636)], color=ORANGE, stroke_w=3.4, radius=16)

    # Top Slow Track group: MobileNetV3 Readers (Gate 1-6 + Arrows x2)
    c.white_card(902, 212, 602, 294, stroke=ORANGE, stroke_w=2.4, rx=20)
    c.text(1203, 256, "MobileNetV3 Sign Readers", size=25, weight=700, color=NAVY, anchor="middle")

    # Sub-card 1: Gate Reader (x1)
    c.dark_card(
        930,
        282,
        262,
        196,
        eyebrow="GATE  ·  ×1",
        title="Digits 1 – 6",
        subtitle="Top 2/3 screen crop",
        accent=ORANGE,
        title_size=26,
        sub_size=17,
    )
    # Sub-card 2: Arrow Readers (x2)
    c.dark_card(
        1214,
        282,
        262,
        196,
        eyebrow="FOOD / RESTROOM · ×2",
        title="Arrows ← ↑ →",
        subtitle="Destination row crop",
        accent=ORANGE,
        title_size=26,
        sub_size=17,
    )

    # Bottom Slow Track card: Single unified Distance Net (x3 models)
    c.dark_card(
        902,
        544,
        602,
        186,
        eyebrow="DISTANCE ESTIMATOR  ·  ×3 CATEGORY MODELS",
        title="Distance Net",
        subtitle="Near (< 5 m)  ·  Medium (5–15 m)  ·  Far (> 15 m)",
        accent=ORANGE,
        title_size=29,
        sub_size=18.5,
    )

    # Bottom summary pill spelling out the 3 + 3 + 3 = 9 math cleanly
    c.pill(800, 834, 520, 48, "3 + 3 + 3  =  9 Core ML Models  ·  Offline", fill=NAVY, stroke=ORANGE, text_color=WHITE, size=19.5)

    return c.save(OUT_DIR / "01_vision_two_track.svg")


# ----------------------------------------------------------------------
# 02 — VISION (2/2): Targeted Crops & 3-Cue Distance Fusion
# ----------------------------------------------------------------------


def build_02_vision_distance_and_reading() -> Path:
    c = SvgCanvas(
        aria_label=(
            "Targeted crops read gate digits from the top two-thirds and arrows from destination rows, "
            "while three visual cues—Full Scene (Context), Sign Crop (Clarity), and Box Geometry (Scale)—fuse to estimate distance."
        )
    )
    c.draw_zoom_breadcrumb(["vision"])

    # ------------------------------------------------------------------
    # Left Panel: TARGETED CROPS
    # ------------------------------------------------------------------
    c.mint_panel(55, 112, 525, 738, rx=26)
    c.pill(318, 158, 250, 40, "TARGETED CROPS", fill=TEAL, stroke=None, text_color=WHITE, size=15.5)

    # Top example: Gate Display (Top 2/3 crop)
    c.white_card(90, 206, 455, 290, stroke=MINT_BORDER, stroke_w=2.0, rx=20)
    c.text(318, 240, "Gate Display", size=22, weight=700, color=NAVY, anchor="middle")
    gx, gy, gw, gh = 128, 264, 206, 202
    c.rect(gx, gy, gw, gh, fill="#1B2A44", stroke=NAVY, stroke_w=2.4, rx=10)
    c.rect(gx + 10, gy + 10, gw - 20, 114, fill="#263B5E", rx=6)
    c.text(gx + gw / 2, gy + 48, "GATE", size=18, weight=700, color=MUTED_ON_DARK, anchor="middle", letter_spacing=2.2)
    c.text(gx + gw / 2, gy + 104, "5", size=54, weight=700, color=WHITE, anchor="middle")
    c.rect(gx + 10, gy + 134, gw - 20, 56, fill="#142033", rx=6)
    c.line(gx + 24, gy + 154, gx + gw - 24, gy + 154, stroke=DIVIDER, stroke_w=4)
    c.line(gx + 24, gy + 172, gx + gw - 52, gy + 172, stroke=DIVIDER, stroke_w=4)
    c.rect(gx - 5, gy - 5, gw + 10, 136, fill="none", stroke=ORANGE, stroke_w=4.0, rx=10, dash="8 5")

    c.polyline_arrow([(344, 332), (390, 332)], color=ORANGE, stroke_w=3.4)
    c.pill(460, 310, 120, 40, "Top 2/3", fill=ORANGE_SOFT, stroke=ORANGE, text_color=ORANGE, size=18)
    c.text(460, 370, "1 – 6", size=30, weight=700, color=NAVY, anchor="middle")

    # Bottom example: Stacked Sign (Arrow row crop)
    c.white_card(90, 530, 455, 286, stroke=MINT_BORDER, stroke_w=2.0, rx=20)
    c.text(318, 566, "Destination Row", size=22, weight=700, color=NAVY, anchor="middle")
    sx, sy, sw = 122, 608, 248
    c.rect(sx, sy, sw, 56, fill="#2A3342", rx=6, opacity=0.4)
    c.circle(sx + 28, sy + 28, 13, fill=WHITE, opacity=0.5)
    c.icon("arrow_up", sx + 28, sy + 28, color="#2A3342", scale=0.52, stroke_w=3.0)
    c.text(sx + 58, sy + 35, "Washrooms", size=18, weight=700, color=WHITE, anchor="start", opacity=0.6)

    r2y = sy + 64
    c.rect(sx, r2y, sw, 64, fill="#1E2530", rx=6)
    c.circle(sx + 32, r2y + 32, 16, fill=WHITE)
    c.icon("arrow_left", sx + 32, r2y + 32, color="#1E2530", scale=0.62, stroke_w=3.2)
    c.text(sx + 64, r2y + 40, "Restaurant", size=20, weight=700, color=WHITE, anchor="start")
    c.rect(sx - 5, r2y - 5, sw + 10, 74, fill="none", stroke=ORANGE, stroke_w=4.0, rx=9, dash="8 5")

    c.polyline_arrow([(380, r2y + 32), (420, r2y + 32)], color=ORANGE, stroke_w=3.4)
    c.text(478, r2y + 40, "← ↑ →", size=28, weight=700, color=ORANGE, anchor="middle")

    # ------------------------------------------------------------------
    # Right Panel: 3-CUE DISTANCE FUSION (keeps 1-word "why" tags!)
    # ------------------------------------------------------------------
    c.mint_panel(614, 112, 931, 738, rx=26)
    c.pill(1080, 158, 286, 40, "3-CUE DISTANCE FUSION", fill=ORANGE, stroke=None, text_color=WHITE, size=15.5)

    cue_x = 656
    cue_w, cue_h = 286, 174

    # Cue 1: Full Scene · Context
    y1 = 212
    c.white_card(cue_x, y1, cue_w, cue_h, stroke=TEAL, stroke_w=2.4, rx=18)
    tx, ty = cue_x + 22, y1 + 24
    c.rect(tx, ty, 78, 126, fill="#DCE6E4", stroke=TEAL, stroke_w=1.8, rx=8)
    c.rect(tx + 16, ty + 28, 46, 18, fill=NAVY, rx=3)
    c.add(f'<polygon points="{tx + 24:.1f},{ty + 84:.1f} {tx + 54:.1f},{ty + 84:.1f} {tx + 72:.1f},{ty + 124:.1f} {tx + 6:.1f},{ty + 124:.1f}" fill="#EFE9DD"/>')
    c.text(cue_x + 122, y1 + 78, "Full Scene", size=24, weight=700, color=NAVY, anchor="start")
    c.text(cue_x + 122, y1 + 112, "Context", size=19, weight=700, color=TEAL, anchor="start")

    # Cue 2: Sign Crop · Clarity
    y2 = 416
    c.white_card(cue_x, y2, cue_w, cue_h, stroke=TEAL, stroke_w=2.4, rx=18)
    tx, ty = cue_x + 22, y2 + 44
    c.rect(tx, ty, 82, 86, fill="#1E2530", stroke=ORANGE, stroke_w=2.4, rx=8)
    c.circle(tx + 22, ty + 43, 10, fill=WHITE)
    c.icon("arrow_left", tx + 22, ty + 43, color="#1E2530", scale=0.4, stroke_w=3.0)
    c.line(tx + 40, ty + 38, tx + 72, ty + 38, stroke=WHITE, stroke_w=3.2)
    c.line(tx + 40, ty + 50, tx + 64, ty + 50, stroke=MUTED_ON_DARK, stroke_w=2.6)
    c.text(cue_x + 122, y2 + 78, "Sign Crop", size=24, weight=700, color=NAVY, anchor="start")
    c.text(cue_x + 122, y2 + 112, "Clarity", size=19, weight=700, color=TEAL, anchor="start")

    # Cue 3: Box Geometry · Scale
    y3 = 620
    c.white_card(cue_x, y3, cue_w, cue_h, stroke=TEAL, stroke_w=2.4, rx=18)
    tx, ty = cue_x + 22, y3 + 24
    c.rect(tx, ty, 78, 126, fill=WHITE, stroke=TEAL_BORDER, stroke_w=1.8, rx=8)
    c.rect(tx + 18, ty + 34, 42, 34, fill=ORANGE_SOFT, stroke=ORANGE, stroke_w=2.4, rx=4)
    c.line(tx + 18, ty + 82, tx + 60, ty + 82, stroke=TEAL, stroke_w=2.4)
    c.line(tx + 68, ty + 34, tx + 68, ty + 68, stroke=TEAL, stroke_w=2.4)
    c.text(cue_x + 122, y3 + 78, "Geometry", size=24, weight=700, color=NAVY, anchor="start")
    c.text(cue_x + 122, y3 + 112, "Scale", size=19, weight=700, color=TEAL, anchor="start")

    # Converging arrows into Distance Net
    net_x, net_y, net_w, net_h = 1026, 408, 224, 190
    c.polyline_arrow([(cue_x + cue_w, y1 + cue_h / 2), (982, y1 + cue_h / 2), (982, 468), (net_x - 4, 468)], color=NAVY, stroke_w=3.0)
    c.polyline_arrow([(cue_x + cue_w, y2 + cue_h / 2), (net_x - 4, y2 + cue_h / 2)], color=NAVY, stroke_w=3.0)
    c.polyline_arrow([(cue_x + cue_w, y3 + cue_h / 2), (982, y3 + cue_h / 2), (982, 538), (net_x - 4, 538)], color=NAVY, stroke_w=3.0)

    c.dark_card(net_x, net_y, net_w, net_h, title="Distance Net", accent=ORANGE, title_size=27)

    # Output 3 distance bands
    bands = [
        ("Near", "< 5 m", TEAL, 290),
        ("Medium", "5 – 15 m", ORANGE, 456),
        ("Far", "> 15 m", NAVY, 622),
    ]
    for title, dist, col, by in bands:
        bh = 94
        bcy = by + bh / 2
        c.polyline_arrow([(net_x + net_w, 503), (1290, 503), (1290, bcy), (1324, bcy)], color=col, stroke_w=3.0)
        c.white_card(1328, by, 182, bh, stroke=col, stroke_w=2.6, rx=16)
        c.text(1419, by + 40, title, size=23, weight=700, color=col, anchor="middle")
        c.text(1419, by + 72, dist, size=20, weight=700, color=NAVY, anchor="middle")

    return c.save(OUT_DIR / "02_vision_distance_and_reading.svg")


# ----------------------------------------------------------------------
# 03 — LANGUAGE (1/2): On-Device STT + Qwen2.5-0.5B Dialogue
# ----------------------------------------------------------------------


def build_03_language_understanding() -> Path:
    c = SvgCanvas(
        aria_label=(
            "On-device speech recognition with adaptive pause feeds Qwen2.5-0.5B via MLX, "
            "either outputting a validated request or looping to clarify through multi-turn dialogue."
        )
    )
    c.draw_zoom_breadcrumb(["language"])

    # Top Pipeline Panel
    c.mint_panel(55, 112, 1490, 412, rx=28)

    # 1. On-Device STT
    c.white_card(106, 198, 308, 166, stroke=TEAL, stroke_w=2.4, rx=18)
    c.icon_badge(170, 260, 28, "mic", fill=TEAL)
    c.text(214, 268, "On-Device STT", size=24, weight=700, color=NAVY, anchor="start")
    c.pill(260, 326, 224, 34, "Adaptive pause", fill=TEAL_SOFT, stroke=TEAL_BORDER, text_color=TEAL, size=16.5)

    c.polyline_arrow([(414, 281), (532, 281)], color=NAVY, stroke_w=3.4)

    # 2. Qwen2.5-0.5B Hero card
    c.dark_card(
        536,
        186,
        384,
        190,
        title="Qwen2.5-0.5B",
        subtitle="4-bit MLX  ·  JSON",
        accent=ORANGE,
        title_size=32,
        sub_size=20,
    )

    # Branch A (Upper Teal): Valid Request
    c.polyline_arrow([(920, 238), (1004, 238), (1004, 212), (1086, 212)], color=TEAL, stroke_w=3.4)
    c.dark_card(
        1090,
        150,
        404,
        124,
        title="Valid Request",
        subtitle="Washroom · Restaurant · Gate 1–6",
        accent=TEAL,
        title_size=26,
        sub_size=17.5,
    )

    # Branch B (Lower Orange): Clarify loop
    c.polyline_arrow([(920, 324), (1004, 324), (1004, 358), (1086, 358)], color=ORANGE, stroke_w=3.4)
    c.white_card(1090, 304, 404, 108, stroke=ORANGE, stroke_w=2.6, rx=18)
    c.icon_badge(1152, 358, 26, "speaker", fill=ORANGE, icon_scale=0.88)
    c.text(1200, 366, "Ask Follow-Up", size=25, weight=700, color=ORANGE, anchor="start")

    # Dashed orange loop back to STT
    c.polyline_arrow(
        [(1292, 412), (1292, 480), (260, 480), (260, 368)],
        color=ORANGE,
        stroke_w=3.2,
        dash="9 6",
        radius=18,
    )
    c.pill(776, 480, 220, 34, "Clarification loop", fill=WHITE, stroke=ORANGE, text_color=ORANGE, size=16.5)

    # Bottom Multi-Turn Dialogue Strip (keeps crisp 1-word User / See2Hear tags!)
    c.rect(55, 562, 1490, 284, fill=ORANGE_SOFT, stroke=ORANGE_BORDER, stroke_w=1.8, rx=28)
    c.text(106, 610, "MULTI-TURN DIALOGUE", size=15, weight=700, color=ORANGE, anchor="start", letter_spacing=2.4)

    # 1. User
    c.white_card(106, 644, 290, 152, stroke=TEAL, stroke_w=2.2, rx=20)
    c.pill(251, 682, 92, 30, "User", fill=TEAL_SOFT, stroke=TEAL_BORDER, text_color=TEAL, size=15)
    c.text(251, 750, "“Find my gate”", size=27, weight=700, color=NAVY, anchor="middle")

    c.polyline_arrow([(396, 720), (452, 720)], color=ORANGE, stroke_w=3.4)

    # 2. See2Hear
    c.white_card(456, 644, 356, 152, stroke=ORANGE, stroke_w=2.6, rx=20)
    c.pill(634, 682, 122, 30, "See2Hear", fill=ORANGE_SOFT, stroke=ORANGE, text_color=ORANGE, size=15)
    c.text(634, 750, "“Which gate?”", size=27, weight=700, color=NAVY, anchor="middle")

    c.polyline_arrow([(812, 720), (868, 720)], color=ORANGE, stroke_w=3.4)

    # 3. User
    c.white_card(872, 644, 214, 152, stroke=TEAL, stroke_w=2.2, rx=20)
    c.pill(979, 682, 92, 30, "User", fill=TEAL_SOFT, stroke=TEAL_BORDER, text_color=TEAL, size=15)
    c.text(979, 750, "“Five”", size=30, weight=700, color=NAVY, anchor="middle")

    c.polyline_arrow([(1086, 720), (1142, 720)], color=TEAL, stroke_w=3.6)

    # 4. Confirmed Gate 5
    c.dark_card(1146, 644, 348, 152, title="Gate 5  ✓", accent=TEAL, title_size=36)

    return c.save(OUT_DIR / "03_language_understanding.svg")


# ----------------------------------------------------------------------
# 04 — LANGUAGE (2/2): Visual Slot-Token Deterministic Templates
# ----------------------------------------------------------------------


def build_04_language_feedback() -> Path:
    c = SvgCanvas(
        aria_label=(
            "Three deterministic speech templates—Searching, Recovery, and Verified—use exact "
            "spoken phrasing via on-device text-to-speech with zero LLM generation at output."
        )
    )
    c.draw_zoom_breadcrumb(["language"])

    c.mint_panel(55, 112, 1490, 738, rx=28)

    # Left 3 template rows — ONE exact verbatim quote from FeedbackHelpers.swift per card
    # Row 1: Searching (Teal)
    y1 = 176
    c.white_card(106, y1, 846, 174, stroke=TEAL, stroke_w=2.6, rx=20)
    c.icon_badge(174, y1 + 87, 32, "search", fill=TEAL)
    c.text(234, y1 + 56, "SEARCHING", size=15.5, weight=700, color=TEAL, anchor="start", letter_spacing=2.4)
    c.text(234, y1 + 114, "“Confirmed. Let’s look for a restaurant.”", size=26, weight=700, color=NAVY, anchor="start")

    c.polyline_arrow([(952, y1 + 87), (1026, y1 + 87), (1026, 481), (1090, 481)], color=TEAL, stroke_w=3.2, radius=16)

    # Row 2: Recovery (Orange)
    y2 = 394
    c.white_card(106, y2, 846, 174, stroke=ORANGE, stroke_w=2.6, rx=20)
    c.icon_badge(174, y2 + 87, 32, "retry", fill=ORANGE)
    c.text(234, y2 + 56, "RECOVERY", size=15.5, weight=700, color=ORANGE, anchor="start", letter_spacing=2.4)
    c.text(234, y2 + 114, "“This sign says Gate 6. Keep panning slowly.”", size=26, weight=700, color=NAVY, anchor="start")

    c.polyline_arrow([(952, y2 + 87), (1090, 481)], color=ORANGE, stroke_w=3.2)

    # Row 3: Verified Result (Deep Navy hero — exact two-part distance + arrow quote)
    y3 = 612
    c.rect(106, y3, 846, 174, fill=NAVY, rx=20)
    c.add(f'<path d="M116 {y3:.1f} A10 10 0 0 0 106 {y3 + 10:.1f} V{y3 + 164:.1f} A10 10 0 0 0 116 {y3 + 174:.1f} Z" fill="{ORANGE}"/>')
    c.icon_badge(174, y3 + 87, 32, "check", fill=ORANGE)
    c.text(234, y3 + 48, "VERIFIED", size=15.5, weight=700, color=ORANGE, anchor="start", letter_spacing=2.4)
    c.text(234, y3 + 96, "“Restaurant sign is 5 to 15 meters away.", size=24.5, weight=700, color=WHITE, anchor="start")
    c.text(234, y3 + 134, "Follow the arrow to the left.”", size=24.5, weight=700, color=MUTED_ON_DARK, anchor="start")

    c.polyline_arrow([(952, y3 + 87), (1026, y3 + 87), (1026, 481), (1090, 481)], color=ORANGE, stroke_w=3.2, radius=16)

    # Right hero panel: On-Device TTS + 3 crisp chips
    c.dark_card(
        1094,
        244,
        398,
        252,
        title="On-Device TTS",
        subtitle="Fixed templates · No LLM",
        accent=ORANGE,
        title_size=32,
        sub_size=19,
    )
    c.icon_badge(1293, 244, 34, "speaker", fill=ORANGE, icon_scale=1.2)

    guarantees = [
        ("Grounded", TEAL, 548),
        ("Audio Ducking", TEAL, 620),
        ("Instant Stop", ORANGE, 692),
    ]
    for gtext, gcol, gy in guarantees:
        c.white_card(1134, gy, 318, 54, stroke=gcol, stroke_w=2.2, rx=27)
        c.icon_badge(1166, gy + 27, 15, "check", fill=gcol, icon_scale=0.6)
        c.text(1200, gy + 34, gtext, size=21, weight=700, color=NAVY, anchor="start")

    return c.save(OUT_DIR / "04_language_feedback.svg")


# ----------------------------------------------------------------------
# 05 — ORCHESTRATION (1/2): 3-Frame Center Lock & 5-Frame Vote
# ----------------------------------------------------------------------


def build_05_orchestration_centering_voting() -> Path:
    c = SvgCanvas(
        aria_label=(
            "Three overlapping consecutive frames (t1, t2, t3) inside the middle 24 percent zone "
            "lock the target, followed by a parallel two-second high haptic hold and five-frame majority vote "
            "using consistent 5 to 15 meter distance notation."
        )
    )
    c.draw_zoom_breadcrumb(["orchestration"])

    # Left Panel: 1 · CENTER LOCK (visualizes 3 layered overlapping frames inside 24% zone!)
    c.mint_panel(55, 112, 700, 738, rx=28)
    c.pill(405, 160, 280, 42, "1  ·  CENTER LOCK", fill=TEAL, stroke=None, text_color=WHITE, size=16)

    # Enlarged camera frame visual showing 24% target zone
    fx, fy, fw, fh = 115, 220, 580, 408
    c.white_card(fx, fy, fw, fh, stroke=NAVY, stroke_w=2.8, rx=20)
    c.line(fx + fw / 2, fy + 16, fx + fw / 2, fy + fh - 16, stroke=MINT_BORDER, stroke_w=1.8, dash="6 6")
    c.line(fx + 16, fy + fh / 2, fx + fw - 16, fy + fh / 2, stroke=MINT_BORDER, stroke_w=1.8, dash="6 6")

    zw, zh = 330, 214
    zx, zy = fx + (fw - zw) / 2, fy + (fh - zh) / 2
    c.rect(zx, zy, zw, zh, fill=ORANGE_SOFT, stroke=ORANGE, stroke_w=3.2, rx=14, dash="8 5")
    c.pill(fx + fw / 2, zy - 22, 162, 34, "Middle 24% zone", fill=ORANGE, stroke=None, text_color=WHITE, size=15.5)

    # 3 layered, slightly shifted overlapping bounding boxes (t1, t2, t3) inside the 24% zone
    bw, bh = 186, 62
    bcx, bcy = fx + fw / 2 - bw / 2, fy + fh / 2 - bh / 2

    # Frame t1 (top-left offset, soft teal dashed)
    x1, y1 = bcx - 30, bcy - 26
    c.rect(x1, y1, bw, bh, fill=TEAL, stroke=None, rx=8, opacity=0.14)
    c.rect(x1, y1, bw, bh, fill="none", stroke=TEAL, stroke_w=2.6, rx=8, dash="6 4")
    c.pill(x1 + 22, y1 - 14, 42, 24, "t1", fill=TEAL, stroke=None, text_color=WHITE, size=14)

    # Frame t2 (bottom-right offset, stronger teal solid)
    x2, y2 = bcx + 28, bcy + 24
    c.rect(x2, y2, bw, bh, fill=TEAL, stroke=None, rx=8, opacity=0.22)
    c.rect(x2, y2, bw, bh, fill="none", stroke=TEAL, stroke_w=3.0, rx=8)
    c.pill(x2 + bw - 22, y2 + bh + 14, 42, 24, "t2", fill=TEAL, stroke=None, text_color=WHITE, size=14)

    # Frame t3 (centered solid sign with crisp orange lock border)
    c.rect(bcx, bcy, bw, bh, fill=NAVY, stroke=ORANGE, stroke_w=3.2, rx=9)
    c.icon("arrow_left", bcx + 30, bcy + bh / 2, color=WHITE, scale=0.78, stroke_w=3.2)
    c.text(bcx + 56, bcy + bh / 2 + 8, "Restaurant", size=20.5, weight=700, color=WHITE, anchor="start")
    c.pill(bcx + bw + 18, bcy + 12, 42, 24, "t3", fill=ORANGE, stroke=None, text_color=WHITE, size=14)

    # Subtle legend directly inside bottom of camera frame explaining t1 / t2 / t3
    c.text(fx + fw / 2, fy + fh - 22, "Same sign overlaps across 3 consecutive frames", size=17, weight=700, color=SLATE, anchor="middle")

    # Arrow directly from the 3-frame overlap into LOCK badge
    c.polyline_arrow([(405, 628), (405, 706)], color=ORANGE, stroke_w=3.8)
    c.pill(405, 752, 386, 62, "3 overlapping frames  →  LOCK", fill=NAVY, stroke=ORANGE, text_color=WHITE, size=21)

    # Bridge arrow
    c.polyline_arrow([(755, 480), (836, 480)], color=ORANGE, stroke_w=4.2)

    # Right Panel: 2 · 5-FRAME VOTE (consistent 5–15 m / > 15 m notation throughout!)
    c.rect(840, 112, 705, 738, fill=ORANGE_SOFT, stroke=ORANGE_BORDER, stroke_w=2.0, rx=28)
    c.pill(1192, 160, 290, 42, "2  ·  5-FRAME VOTE", fill=ORANGE, stroke=None, text_color=WHITE, size=16)

    # Parallel 2s High Pulse bar
    c.white_card(892, 230, 600, 84, stroke=ORANGE, stroke_w=2.6, rx=18)
    c.icon_badge(948, 272, 25, "vibrate", fill=ORANGE, icon_scale=0.84)
    c.text(994, 280, "High Pulse · 2s", size=24, weight=700, color=NAVY, anchor="start")
    c.pill(1366, 272, 212, 40, "Parallel · Hold still", fill=ORANGE_SOFT, stroke=ORANGE, text_color=ORANGE, size=16.5)

    # 5 big visual vote tiles — consistent meter-range convention!
    votes = [
        ("←", "5–15 m", True),
        ("←", "5–15 m", True),
        ("←", "5–15 m", True),
        ("?", "Blur", False),
        ("←", "> 15 m", False),
    ]
    tile_w, tile_h = 108, 174
    gap = 15
    start_x = 892
    tile_y = 374
    for idx, (sym, sub, wins) in enumerate(votes):
        tx = start_x + idx * (tile_w + gap)
        if wins:
            c.rect(tx, tile_y, tile_w, tile_h, fill=NAVY, stroke=ORANGE, stroke_w=3.2, rx=16)
            c.text(tx + tile_w / 2, tile_y + 36, f"#{idx + 1}", size=16, weight=700, color=ORANGE, anchor="middle")
            c.text(tx + tile_w / 2, tile_y + 102, sym, size=48, weight=700, color=WHITE, anchor="middle")
            c.text(tx + tile_w / 2, tile_y + 148, sub, size=18.5, weight=700, color=MUTED_ON_DARK, anchor="middle")
        else:
            c.rect(tx, tile_y, tile_w, tile_h, fill=WHITE, stroke=DIM_BORDER, stroke_w=2.0, rx=16)
            c.text(tx + tile_w / 2, tile_y + 36, f"#{idx + 1}", size=16, weight=700, color=DIM_TEXT, anchor="middle")
            c.text(tx + tile_w / 2, tile_y + 102, sym, size=44, weight=700, color=DIM_TEXT, anchor="middle")
            c.text(tx + tile_w / 2, tile_y + 148, sub, size=18.5, weight=400, color=DIM_TEXT, anchor="middle")

        c.line(tx + tile_w / 2, tile_y + tile_h, tx + tile_w / 2, 594, stroke=ORANGE if wins else DIM_BORDER, stroke_w=3.0 if wins else 1.8)

    c.line(start_x + tile_w / 2, 594, start_x + 4 * (tile_w + gap) + tile_w / 2, 594, stroke=ORANGE, stroke_w=3.2)
    c.polyline_arrow([(1192, 594), (1192, 646)], color=ORANGE, stroke_w=3.8)

    # Crisp majority verdict card (matches tile notation identically!)
    c.dark_card(
        932,
        650,
        520,
        142,
        eyebrow="MAJORITY  ≥ 3 / 5",
        title="← Left  ·  5–15 m",
        accent=ORANGE,
        title_size=34,
    )

    return c.save(OUT_DIR / "05_orchestration_centering_voting.svg")


# ----------------------------------------------------------------------
# 06 — ORCHESTRATION (2/2): Recovery Rows & Accessible 1-Button UI
# ----------------------------------------------------------------------


def build_06_orchestration_recovery_ui() -> Path:
    c = SvgCanvas(
        aria_label=(
            "Orchestration handles Wrong Gate suppression, Blurry Read retries up to 3 times, "
            "and Lost Sign rescanning behind a single full-screen high-contrast accessible button "
            "supporting VoiceOver Magic Tap and safe auto-stop on interruptions."
        )
    )
    c.draw_zoom_breadcrumb(["orchestration"])

    # Left Panel: RECOVERY (3 crisp rows with short 3-word clarifying cues)
    c.mint_panel(55, 112, 865, 738, rx=28)
    c.pill(488, 160, 260, 42, "ERROR RECOVERY", fill=NAVY, stroke=None, text_color=WHITE, size=16)

    rows = [
        ("Wrong Gate", "cross", ORANGE, "Skip & suppress", "Ignores wrong screen", 242),
        ("Blurry Read", "retry", ORANGE, "Retry up to 3×", "Holds track steady", 442),
        ("Lost Sign", "search", TEAL, "Resume fast scan", "Alerts to pan back", 642),
    ]

    for trigger, icon_name, col, action, sub, ry in rows:
        rh = 144
        cy = ry + rh / 2

        c.white_card(102, ry, 250, rh, stroke=col, stroke_w=2.6, rx=20)
        c.icon_badge(227, ry + 52, 28, icon_name, fill=col)
        c.text(227, ry + 114, trigger, size=24, weight=700, color=NAVY, anchor="middle")

        c.polyline_arrow([(352, cy), (434, cy)], color=col, stroke_w=3.6)

        c.dark_card(438, ry, 434, rh, title=action, subtitle=sub, accent=col, title_size=26, sub_size=18.5)

    # Right Panel: 1-BUTTON UI (restores full descriptive VoiceOver & Auto-Stop text!)
    c.mint_panel(960, 112, 585, 738, rx=28)
    c.pill(1252, 160, 260, 42, "1-BUTTON UI", fill=TEAL, stroke=None, text_color=WHITE, size=16)

    px, py, pw, ph = 1106, 214, 292, 466
    c.rect(px, py, pw, ph, fill=NAVY, stroke="#121B2D", stroke_w=3.0, rx=38, extra='filter="url(#soft-shadow)"')
    sx, sy, sw, sh = px + 11, py + 11, pw - 22, ph - 22
    c.rect(sx, sy, sw, sh, fill=APP_BLUE, rx=28)
    c.rect(sx + (sw - 84) / 2, sy + 10, 84, 18, fill="#0B101B", rx=9)
    c.text(sx + sw / 2, sy + 228, "Start", size=58, weight=700, color=WHITE, anchor="middle")
    c.pill(sx + sw / 2, sy + 368, 196, 38, "> 7:1 Contrast", fill=NAVY, stroke=WHITE, text_color=WHITE, size=17)

    # Two clear, self-explanatory accessibility cards
    c.white_card(1002, 712, 240, 96, stroke=TEAL, stroke_w=2.4, rx=18)
    c.text(1122, 752, "VoiceOver", size=22, weight=700, color=NAVY, anchor="middle")
    c.text(1122, 782, "Magic Tap ready", size=17.5, weight=400, color=SLATE, anchor="middle")

    c.white_card(1262, 712, 240, 96, stroke=ORANGE, stroke_w=2.4, rx=18)
    c.text(1382, 752, "Safe Auto-Stop", size=22, weight=700, color=NAVY, anchor="middle")
    c.text(1382, 782, "Handles interrupts", size=17.5, weight=400, color=SLATE, anchor="middle")

    return c.save(OUT_DIR / "06_orchestration_recovery_ui.svg")


# ----------------------------------------------------------------------
# 07 — HAPTIC (1/1): Visible OFF->LOW->HIGH Graph + Clear Context Cards
# ----------------------------------------------------------------------


def build_07_haptic_design() -> Path:
    c = SvgCanvas(
        aria_label=(
            "Apple Core Haptics runs a continuous 400 millisecond looping pulse that dynamically "
            "ramps across Off (sweeping empty space), Low 40% (sign spotted — keep centering), "
            "and High 100% (sign centered — hold still for 2 seconds)."
        )
    )
    c.draw_zoom_breadcrumb(["haptic"])

    # Top Panel: Clearly visible OFF -> LOW (40%) -> HIGH (100%) looping progression
    c.mint_panel(55, 112, 1490, 232, rx=26)
    c.text(104, 152, "CORE HAPTICS  ·  CONTINUOUS LOOPING PULSE", size=15, weight=700, color=TEAL, anchor="start", letter_spacing=2.4)
    c.pill(1364, 146, 290, 36, "Dynamic ramp · Zero lag", fill=WHITE, stroke=TEAL, text_color=NAVY, size=16)

    base_y = 288
    c.line(104, base_y, 1496, base_y, stroke=DIVIDER, stroke_w=2.2)

    # Phase 1: OFF (flat line)
    c.line(120, base_y, 400, base_y, stroke=DIM_TEXT, stroke_w=5.0)
    c.text(260, 248, "OFF", size=19, weight=700, color=DIM_TEXT, anchor="middle")

    # Phase 2: LOW (40%) — prominently visible Teal pulse bars + subtle soft-teal highlight
    c.rect(438, base_y - 68, 396, 68, fill=TEAL, rx=12, opacity=0.10)
    for start_x in [456, 716]:
        c.rect(start_x, base_y - 54, 100, 54, fill=TEAL, rx=10)
    c.text(636, 208, "LOW  (40%)", size=19, weight=700, color=TEAL, anchor="middle")

    # Phase 3: HIGH (100%) — tall sharp Orange pulse bars cleanly below top-right pill
    c.rect(942, base_y - 94, 412, 94, fill=ORANGE, rx=12, opacity=0.10)
    for start_x in [964, 1224]:
        c.rect(start_x, base_y - 88, 100, 88, fill=ORANGE, rx=6)
    c.text(1144, 186, "HIGH  (100%)", size=19, weight=700, color=ORANGE, anchor="middle")

    # Clean timing bracket underneath Cycle 4 (120 ms pulse / 400 ms period)
    c.line(964, 308, 1064, 308, stroke=ORANGE, stroke_w=2.8)
    c.text(1014, 328, "120 ms pulse", size=15.5, weight=700, color=ORANGE, anchor="middle")
    c.line(964, 308, 1224, 308, stroke=NAVY, stroke_w=1.8, dash="4 4")
    c.text(1162, 328, "400 ms period", size=15.5, weight=700, color=NAVY, anchor="middle")

    # Bottom 3 Tactile Level Cards (prominent LOW bursts + restored clear context strings!)
    levels = [
        ("OFF", "Sweeping empty space or speaking", "No vibration", DIM_TEXT, DIM_FILL, DIM_BORDER, "off", 374),
        ("LOW · 40%", "Sign spotted — keep centering", "Gentle rhythmic pulse", TEAL, TEAL_SOFT, TEAL, "low", 538),
        ("HIGH · 100%", "Sign centered — hold still (2s)", "Strong sharp pulse", ORANGE, NAVY, ORANGE, "high", 702),
    ]

    for tag, meaning, feel, col, fill, stroke, kind, ly in levels:
        lh = 138
        cy = ly + lh / 2
        if kind == "high":
            c.rect(55, ly, 1490, lh, fill=NAVY, stroke=ORANGE, stroke_w=3.0, rx=22)
            c.add(
                f'<path d="M65 {ly:.1f} A10 10 0 0 0 55 {ly + 10:.1f} '
                f'V{ly + lh - 10:.1f} A10 10 0 0 0 65 {ly + lh:.1f} Z" fill="{ORANGE}"/>'
            )
            tcol, scol = WHITE, MUTED_ON_DARK
        elif kind == "low":
            c.rect(55, ly, 1490, lh, fill=TEAL_SOFT, stroke=TEAL, stroke_w=3.0, rx=22)
            c.add(
                f'<path d="M65 {ly:.1f} A10 10 0 0 0 55 {ly + 10:.1f} '
                f'V{ly + lh - 10:.1f} A10 10 0 0 0 65 {ly + lh:.1f} Z" fill="{TEAL}"/>'
            )
            tcol, scol = NAVY, SLATE
        else:
            c.rect(55, ly, 1490, lh, fill=fill, stroke=stroke, stroke_w=2.2, rx=22)
            tcol, scol = NAVY, SLATE

        # Left level pill
        c.pill(192, cy, 198, 54, tag, fill=col if kind != "off" else "#DDE5E3", stroke=None, text_color=WHITE if kind != "off" else SLATE, size=21.5)

        # Center bold tactile waveform (x=340..845)
        wx0, wx1 = 340, 845
        if kind == "off":
            c.line(wx0, cy, wx1, cy, stroke=DIM_TEXT, stroke_w=4.4, dash="12 10")
        elif kind == "low":
            pts = [f"M{wx0} {cy:.1f}"]
            for k in range(3):
                sx = wx0 + 22 + k * 160
                c.rect(sx - 6, cy - 38, 108, 76, fill=TEAL, rx=14, opacity=0.14)
                pts.append(
                    f"L{sx} {cy:.1f} "
                    f"Q{sx + 12} {cy - 44:.1f} {sx + 24} {cy:.1f} "
                    f"Q{sx + 36} {cy + 44:.1f} {sx + 48} {cy:.1f} "
                    f"Q{sx + 60} {cy - 44:.1f} {sx + 72} {cy:.1f} "
                    f"Q{sx + 84} {cy + 44:.1f} {sx + 96} {cy:.1f}"
                )
            pts.append(f"L{wx1} {cy:.1f}")
            c.add(f'<path d="{" ".join(pts)}" fill="none" stroke="{TEAL}" stroke-width="6.0" stroke-linecap="round" stroke-linejoin="round"/>')
        else:
            pts = [f"M{wx0} {cy:.1f}"]
            for k in range(3):
                sx = wx0 + 22 + k * 160
                c.rect(sx - 6, cy - 48, 108, 96, fill=ORANGE, rx=14, opacity=0.18)
                pts.append(
                    f"L{sx} {cy:.1f} L{sx + 13} {cy - 48:.1f} L{sx + 26} {cy + 48:.1f} "
                    f"L{sx + 39} {cy - 48:.1f} L{sx + 52} {cy + 48:.1f} "
                    f"L{sx + 65} {cy - 48:.1f} L{sx + 78} {cy + 44:.1f} L{sx + 92} {cy:.1f}"
                )
            pts.append(f"L{wx1} {cy:.1f}")
            c.add(f'<path d="{" ".join(pts)}" fill="none" stroke="{ORANGE}" stroke-width="5.8" stroke-linecap="round" stroke-linejoin="round"/>')

        # Right restored clear context + feel
        c.text(900, cy - 10, meaning, size=25, weight=700, color=tcol, anchor="start")
        c.text(900, cy + 24, feel, size=19, weight=400, color=scol, anchor="start")

    return c.save(OUT_DIR / "07_haptic_design.svg")


# ----------------------------------------------------------------------
# 08 — ZOOM-OUT: Module-Level Comparison vs Existing Approaches
# ----------------------------------------------------------------------


def build_08_subsystem_comparison() -> Path:
    c = SvgCanvas(
        aria_label=(
            "Module-level comparison contrasting Existing Approaches "
            "(Seeing AI, Lookout, Find My Things, Sullivan Plus) with See2Hear across "
            "Vision, Language, Orchestration, and Haptic."
        )
    )
    c.draw_zoom_breadcrumb(["vision", "language", "orchestration", "haptic"])

    c.mint_panel(55, 112, 1490, 738, rx=28)

    c1_x, c1_w = 90, 260
    c2_x, c2_w = 374, 520
    c3_x, c3_w = 918, 592

    # Highlighted See2Hear column
    c.rect(c3_x - 3, 141, c3_w + 6, 680, fill="none", stroke=ORANGE, stroke_w=3.2, rx=25)
    c.rect(c3_x, 144, c3_w, 674, fill=NAVY, stroke=None, rx=22)
    c.add(
        f'<path d="M{c3_x + 11:.1f} 144 A11 11 0 0 0 {c3_x:.1f} 155 '
        f'V807 A11 11 0 0 0 {c3_x + 11:.1f} 818 Z" fill="{ORANGE}"/>'
    )

    # Column headers ("Existing Approaches" per user preference)
    c.text(c1_x + 14, 214, "SUBSYSTEM", size=15.5, weight=700, color=TEAL, anchor="start", letter_spacing=2.4)

    c.white_card(c2_x, 146, c2_w, 106, stroke=MINT_BORDER, stroke_w=2.0, rx=18)
    c.text(c2_x + c2_w / 2, 190, "Existing Approaches", size=26, weight=700, color=NAVY, anchor="middle")
    c.text(c2_x + c2_w / 2, 224, "Seeing AI · Lookout · Find My Things · Sullivan+", size=16.5, weight=400, color=SLATE, anchor="middle")

    c.text(c3_x + c3_w / 2 + 4, 190, "See2Hear", size=30, weight=700, color=WHITE, anchor="middle")
    c.text(c3_x + c3_w / 2 + 4, 224, "Airport-Adapted On-Device", size=18, weight=700, color=ORANGE, anchor="middle")

    rows = [
        ("Vision", "eye", "Generic OCR & labels", "9 airport sign & distance models", 276),
        ("Language", "mic", "Fixed modes & rules", "On-device multi-turn Qwen2.5", 412),
        ("Orchestration", "hub", "Single-frame readouts", "3-frame lock + 5-frame vote", 548),
        ("Haptic", "vibrate", "Basic cue or none", "3-level eyes-free aim guidance", 684),
    ]

    for idx, (subsys, icon_name, existing_txt, s2h_txt, ry) in enumerate(rows):
        rh = 116
        cy = ry + rh / 2

        if idx > 0:
            c.line(c3_x + 28, ry - 10, c3_x + c3_w - 24, ry - 10, stroke=DIVIDER, stroke_w=1.5)

        c.icon_badge(c1_x + 34, cy, 24, icon_name, fill=TEAL, icon_scale=0.82)
        c.text(c1_x + 74, cy + 8, subsys, size=25, weight=700, color=NAVY, anchor="start")

        c.white_card(c2_x, ry, c2_w, rh, stroke=DIM_BORDER, stroke_w=1.8, rx=16)
        c.circle(c2_x + 38, cy, 11, fill="#DCE5E3", stroke=SLATE, stroke_w=2.0)
        c.text(c2_x + 68, cy + 8, existing_txt, size=23, weight=400, color=SLATE, anchor="start")

        c.icon_badge(c3_x + 56, cy, 20, "check", fill=ORANGE, icon_scale=0.74)
        c.text(c3_x + 94, cy + 8, s2h_txt, size=24, weight=700, color=WHITE, anchor="start")

    return c.save(OUT_DIR / "08_subsystem_comparison.svg")


def build_all() -> list[Path]:
    return [
        build_01_vision_two_track(),
        build_02_vision_distance_and_reading(),
        build_03_language_understanding(),
        build_04_language_feedback(),
        build_05_orchestration_centering_voting(),
        build_06_orchestration_recovery_ui(),
        build_07_haptic_design(),
        build_08_subsystem_comparison(),
    ]


if __name__ == "__main__":
    for p in build_all():
        print("Built", p)
