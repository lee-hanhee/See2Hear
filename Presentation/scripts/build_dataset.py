"""Generate Video Sign Dataset presentation SVGs (3 slides) — icon-first, <= 20 words."""

from __future__ import annotations

from pathlib import Path

from svg_kit import (
    DIM_BORDER,
    DIM_TEXT,
    DIVIDER,
    MINT_BORDER,
    MUTED_ON_DARK,
    NAVY,
    ORANGE,
    ORANGE_BORDER,
    ORANGE_SOFT,
    REPO_ROOT,
    SLATE,
    SVG_OUT,
    TEAL,
    TEAL_BORDER,
    TEAL_SOFT,
    WHITE,
    SvgCanvas,
)

OUT_DIR = SVG_OUT / "dataset"
FRAMES_DIR = REPO_ROOT / "test_data" / "vision" / "frames"

FRAME_CLEAR = FRAMES_DIR / "frame_001830.png"
FRAME_CROPPED = FRAMES_DIR / "frame_000564.png"
FRAME_DISTANT = FRAMES_DIR / "frame_000730.png"
FRAME_GATE = FRAMES_DIR / "frame_000591.png"


# ----------------------------------------------------------------------
# 01 — Public Dataset Gap -> Waterloo Airport (YKF) 11-Train / 1-Test Split
# ----------------------------------------------------------------------


def build_01_video_collection() -> Path:
    c = SvgCanvas(
        aria_label=(
            "Public datasets contain fewer than 10 washroom or restaurant signs and 0 gate displays. "
            "We recorded 12 Waterloo Airport (YKF) videos split strictly at the video level into "
            "11 Train videos (1,058 frames) and 1 held-out Test video (100 frames)."
        )
    )

    # Top Band: Public Dataset Limits (<10, <10, 0)
    c.rect(55, 52, 1490, 276, fill=ORANGE_SOFT, stroke=ORANGE_BORDER, stroke_w=2.0, rx=28)
    c.pill(168, 102, 152, 40, "PUBLIC", fill=ORANGE, stroke=None, text_color=WHITE, size=17)

    pub_cards = [
        ("washroom", "<10", TEAL, False, 120),
        ("restaurant", "<10", TEAL, False, 594),
        ("gate", "0", ORANGE, True, 1068),
    ]
    for icon_name, val, col, highlight, cx0 in pub_cards:
        cw, ch = 412, 156
        cy0 = 142
        if highlight:
            c.rect(cx0, cy0, cw, ch, fill=NAVY, stroke=ORANGE, stroke_w=3.2, rx=20)
            c.icon_badge(cx0 + 88, cy0 + ch / 2, 34, icon_name, fill=ORANGE, icon_scale=1.2)
            c.text(cx0 + 266, cy0 + ch / 2 + 20, val, size=62, weight=700, color=ORANGE, anchor="middle")
        else:
            c.white_card(cx0, cy0, cw, ch, stroke=ORANGE_BORDER, stroke_w=2.2, rx=20)
            c.icon_badge(cx0 + 88, cy0 + ch / 2, 34, icon_name, fill=col, icon_scale=1.2)
            c.text(cx0 + 266, cy0 + ch / 2 + 20, val, size=56, weight=700, color=NAVY, anchor="middle")

    # Downward transition arrow
    c.polyline_arrow([(800, 328), (800, 384)], color=TEAL, stroke_w=4.4)

    # Bottom Band: Waterloo Airport (YKF) 12 Videos -> 11 Train / 1 Test Split
    c.mint_panel(55, 390, 1490, 458, rx=28)

    # Left Hero Card: YKF · 12 Videos
    c.rect(108, 452, 356, 334, fill=NAVY, rx=24)
    c.add('<path d="M120 452 A12 12 0 0 0 108 464 V774 A12 12 0 0 0 120 786 Z" fill="#3F8080"/>')
    c.icon_badge(224, 546, 36, "plane", fill=TEAL, icon_scale=1.3)
    c.icon_badge(348, 546, 36, "video", fill=ORANGE, icon_scale=1.25)
    c.text(290, 668, "YKF", size=54, weight=700, color=WHITE, anchor="middle")
    c.pill(290, 732, 168, 44, "12", fill="#2A3A59", stroke=TEAL, text_color=WHITE, size=24)

    c.polyline_arrow([(464, 619), (534, 619)], color=TEAL, stroke_w=4.0)

    # Right Split Panel: 11 Train (1,058) | lock | 1 Test (100)
    c.white_card(540, 452, 952, 334, stroke=TEAL_BORDER, stroke_w=2.4, rx=24)

    # 11 Train Video Tiles (2 rows: 6 + 5)
    c.pill(670, 502, 186, 42, "11 Train", fill=TEAL, stroke=None, text_color=WHITE, size=20)
    c.text(986, 514, "1,058", size=44, weight=700, color=NAVY, anchor="end")

    for i in range(11):
        row = i // 6
        col = i % 6
        vx = 582 + col * 72
        vy = 562 + row * 94
        c.rect(vx, vy, 58, 72, fill=TEAL_SOFT, stroke=TEAL, stroke_w=2.2, rx=10)
        c.icon("video", vx + 29, vy + 36, color=TEAL, scale=0.82, stroke_w=2.4)

    # Strict Video-Level Leakage Boundary (dashed line + lock badge)
    c.line(1082, 482, 1082, 758, stroke=ORANGE, stroke_w=3.2, dash="10 7")
    c.icon_badge(1082, 620, 26, "lock", fill=ORANGE, icon_scale=0.92)

    # 1 Held-Out Test Video Tile
    c.pill(1290, 502, 162, 42, "1 Test", fill=ORANGE, stroke=None, text_color=WHITE, size=20)
    c.text(1290, 616, "100", size=50, weight=700, color=ORANGE, anchor="middle")
    c.rect(1248, 654, 84, 86, fill=ORANGE_SOFT, stroke=ORANGE, stroke_w=3.0, rx=14)
    c.icon("video", 1290, 697, color=ORANGE, scale=1.15, stroke_w=2.6)

    return c.save(OUT_DIR / "01_video_collection.svg")


# ----------------------------------------------------------------------
# 02 — Real Challenging Samples + Full Annotation Schema (with Distance & Synth)
# ----------------------------------------------------------------------


def build_02_video_samples_and_labels() -> Path:
    c = SvgCanvas(
        aria_label=(
            "Four real Waterloo Airport video frames showing clear, cropped, distant, and blurry gate signs, "
            "annotated with bounding boxes, arrows or gate numbers 1 to 6, three distance bands "
            "(under 5m, 5 to 15m, over 15m), plus 450 synthetic gate headers."
        )
    )

    # Left 2x2 Panel: 4 Real Waterloo Airport Frames
    c.mint_panel(55, 52, 824, 796, rx=28)

    # Frame specs: (path, label, accent_color, x, y, img_y_offset_frac)
    tile_w, tile_h = 370, 360
    tiles = [
        (FRAME_CLEAR, "Clear", TEAL, 88, 86, 0.08),
        (FRAME_CROPPED, "Cropped", ORANGE, 478, 86, 0.02),
        (FRAME_DISTANT, "Distant", TEAL, 88, 464, 0.28),
        (FRAME_GATE, "Gate", ORANGE, 478, 464, 0.16),
    ]
    for fpath, label, col, tx, ty, y_frac in tiles:
        # 1080x1920 image scaled to tile_w
        sc = tile_w / 1080.0
        img_w = tile_w
        img_h = 1920.0 * sc
        img_x = tx
        img_y = ty - img_h * y_frac
        c.embed_image(fpath, tx, ty, tile_w, tile_h, rx=18, img_x=img_x, img_y=img_y, img_w=img_w, img_h=img_h)
        c.rect(tx, ty, tile_w, tile_h, fill="none", stroke=col, stroke_w=3.0, rx=18)
        c.pill(tx + tile_w / 2, ty + tile_h - 32, 148, 38, label, fill=NAVY, stroke=col, text_color=WHITE, size=18)

    # Arrow bridging frames -> annotation schema
    c.polyline_arrow([(879, 450), (928, 450)], color=ORANGE, stroke_w=4.2)

    # Right Panel: Annotation Schema (including Distance Bands & +450 Synth)
    c.mint_panel(932, 52, 613, 796, rx=28)

    # Top zoomed sign crop from frame_001830.png with Orange bbox overlay
    cx0, cy0, cw0, ch0 = 968, 88, 541, 186
    c.white_card(cx0, cy0, cw0, ch0, stroke=TEAL, stroke_w=2.4, rx=20)
    ix, iy, iw, ih = cx0 + 14, cy0 + 14, cw0 - 28, ch0 - 28
    # Zoom onto the Washrooms sign [215..855, 495..605] in frame_001830.png (1080x1920)
    sc_z = iw / 720.0
    c.embed_image(
        FRAME_CLEAR,
        ix,
        iy,
        iw,
        ih,
        rx=14,
        img_x=ix - 175 * sc_z,
        img_y=iy - 445 * sc_z,
        img_w=1080 * sc_z,
        img_h=1920 * sc_z,
    )
    # Tight Orange bounding box around the real Washrooms sign
    bx = ix + (215 - 175) * sc_z
    by = iy + (495 - 445) * sc_z
    bw = (855 - 215) * sc_z
    bh = (605 - 495) * sc_z
    c.rect(bx, by, bw, bh, fill="none", stroke=ORANGE, stroke_w=4.0, rx=8)

    # 4 crisp annotation chips
    rows = [
        ("bbox", "Box", TEAL, False, 308),
        ("arrow_left", "← ↑ →   ·   1–6", TEAL, False, 434),
        ("distance", "<5  ·  5–15  ·  >15m", ORANGE, True, 560),
        ("synth", "+450 Synth", ORANGE, False, 686),
    ]
    for icon_name, label, col, dark_hero, ry in rows:
        rh = 104
        cy = ry + rh / 2
        if dark_hero:
            c.rect(968, ry, 541, rh, fill=NAVY, stroke=ORANGE, stroke_w=2.8, rx=20)
            c.icon_badge(1038, cy, 30, icon_name, fill=ORANGE, icon_scale=1.1)
            c.text(1094, cy + 10, label, size=28, weight=700, color=WHITE, anchor="start")
        else:
            c.white_card(968, ry, 541, rh, stroke=col, stroke_w=2.6, rx=20)
            c.icon_badge(1038, cy, 30, icon_name, fill=col, icon_scale=1.1)
            c.text(1094, cy + 10, label, size=29, weight=700, color=NAVY, anchor="start")

    return c.save(OUT_DIR / "02_video_samples_and_labels.svg")


# ----------------------------------------------------------------------
# 03 — Class Counts (Train) & Distance Skew (Held-Out Test)
# ----------------------------------------------------------------------


def build_03_video_distribution() -> Path:
    c = SvgCanvas(
        aria_label=(
            "Training positives total 417 washroom, 278 restaurant, and 344 gate signs. "
            "Held-out test distance bands reveal severe skew: washroom 28 near, 28 medium, 10 far; "
            "restaurant 13 near, 11 medium, 0 far; gate 0 near, 8 medium, 8 far."
        )
    )

    # ------------------------------------------------------------------
    # Left Panel: Train Positives (417 / 278 / 344)
    # ------------------------------------------------------------------
    c.mint_panel(55, 52, 708, 796, rx=28)
    c.pill(409, 104, 168, 42, "Train", fill=TEAL, stroke=None, text_color=WHITE, size=20)

    base_y = 694
    max_h = 460
    max_val = 450.0
    c.line(112, base_y, 706, base_y, stroke=NAVY, stroke_w=2.8)
    # Subtle reference gridlines
    for frac in [0.33, 0.67, 1.0]:
        gy = base_y - max_h * frac
        c.line(112, gy, 706, gy, stroke=MINT_BORDER, stroke_w=1.6, dash="6 6")

    train_bars = [
        ("washroom", 417, TEAL, 212),
        ("restaurant", 278, NAVY, 409),
        ("gate", 344, ORANGE, 606),
    ]
    bar_w = 114
    for icon_name, val, col, cx_bar in train_bars:
        bh = (val / max_val) * max_h
        by = base_y - bh
        c.rect(cx_bar - bar_w / 2, by, bar_w, bh, fill=col, rx=12)
        c.text(cx_bar, by - 18, str(val), size=34, weight=700, color=NAVY, anchor="middle")
        c.icon_badge(cx_bar, base_y + 62, 34, icon_name, fill=col, icon_scale=1.2)

    # ------------------------------------------------------------------
    # Right Panel: Held-Out Test by Distance Band (Near / Med / Far)
    # ------------------------------------------------------------------
    c.mint_panel(800, 52, 745, 796, rx=28)
    c.pill(920, 104, 140, 42, "Test", fill=ORANGE, stroke=None, text_color=WHITE, size=20)

    # Compact 3-color legend at top right
    legend = [("Near", TEAL, 1114), ("Med", ORANGE, 1254), ("Far", NAVY, 1394)]
    for lname, lcol, lx in legend:
        c.rect(lx, 91, 22, 22, fill=lcol, rx=5)
        c.text(lx + 32, 109, lname, size=21, weight=700, color=NAVY, anchor="start")

    c.line(854, base_y, 1492, base_y, stroke=NAVY, stroke_w=2.8)
    for frac in [0.33, 0.67, 1.0]:
        gy = base_y - max_h * frac
        c.line(854, gy, 1492, gy, stroke=MINT_BORDER, stroke_w=1.6, dash="6 6")

    test_groups = [
        ("washroom", [28, 28, 10], 964),
        ("restaurant", [13, 11, 0], 1174),
        ("gate", [0, 8, 8], 1384),
    ]
    g_colors = [TEAL, ORANGE, NAVY]
    gb_w = 46
    gb_gap = 10
    max_test = 30.0

    for icon_name, vals, gcx in test_groups:
        start_gx = gcx - (3 * gb_w + 2 * gb_gap) / 2
        for idx, (val, col) in enumerate(zip(vals, g_colors)):
            bx = start_gx + idx * (gb_w + gb_gap)
            bcx = bx + gb_w / 2
            if val > 0:
                bh = (val / max_test) * max_h
                by = base_y - bh
                c.rect(bx, by, gb_w, bh, fill=col, rx=8)
                c.text(bcx, by - 14, str(val), size=24, weight=700, color=NAVY, anchor="middle")
            else:
                # Highlight structural zero gap cleanly!
                c.rect(bx, base_y - 38, gb_w, 38, fill=ORANGE_SOFT, stroke=ORANGE, stroke_w=2.4, rx=8, dash="5 4")
                c.text(bcx, base_y - 11, "0", size=24, weight=700, color=ORANGE, anchor="middle")

        c.icon_badge(gcx, base_y + 62, 34, icon_name, fill=NAVY, icon_scale=1.2)

    return c.save(OUT_DIR / "03_video_distribution.svg")


def build_all() -> list[Path]:
    return [
        build_01_video_collection(),
        build_02_video_samples_and_labels(),
        build_03_video_distribution(),
    ]


if __name__ == "__main__":
    for p in build_all():
        print("Built", p)
