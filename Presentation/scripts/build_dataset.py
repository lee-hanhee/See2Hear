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
# Actual motion-blurred test-video frame 2208 at 73.601667 s; no synthetic blur.
# ffmpeg -i test_data/vision/IMG_8458.MOV -vf 'select=eq(n\,2208)' -fps_mode vfr -frames:v 1 <output>
FRAME_BLURRY = REPO_ROOT / "Presentation" / "assets" / "dataset" / "IMG_8458_frame_002208_blurry.png"


# ----------------------------------------------------------------------
# 01 — Waterloo Airport (YKF) 11-Train / 1-Test Split
# ----------------------------------------------------------------------


def build_01_video_collection() -> Path:
    c = SvgCanvas(
        title="Dataset: Airport Footage",
        aria_label=(
            "We collected 12 Waterloo Airport (YKF) videos, approximately one minute each. "
            "Random sampling selects 100 frames per video. The video-level split provides "
            "11 Train videos (1,100 frames) and 1 held-out Test video (100 frames)."
        ),
    )

    # Larger centered panel with a sampling stage between collection and split counts.
    c.mint_panel(230, 114, 1140, 742, rx=28)

    # Hero header: plane + YKF · 12 Videos.
    c.rect(278, 154, 1044, 132, fill=NAVY, rx=22)
    c.add(f'<path d="M290 154 A12 12 0 0 0 278 166 V274 A12 12 0 0 0 290 286 Z" fill="{TEAL}"/>')
    c.icon_badge(368, 220, 34, "plane", fill=TEAL, icon_scale=1.25)
    c.text(500, 236, "YKF", size=48, weight=700, color=WHITE, anchor="middle")
    c.line(610, 180, 610, 260, stroke=DIVIDER, stroke_w=2.4)
    c.icon_badge(680, 220, 30, "video", fill=ORANGE, icon_scale=1.1)
    c.text(1000, 233, "12 videos, ~1 min each", size=36, weight=700, color=WHITE, anchor="middle")

    # Video -> randomly selected frames -> 100 sampled frames per video.
    c.white_card(278, 318, 1044, 200, stroke=TEAL_BORDER, stroke_w=2.2, rx=22)
    c.icon_badge(390, 400, 36, "video", fill=TEAL, icon_scale=1.3)
    c.text(390, 477, "Video", size=26, weight=700, color=SLATE, anchor="middle")
    c.polyline_arrow([(460, 400), (565, 400)], color=TEAL, stroke_w=3.2)
    for i in range(7):
        selected = i in (0, 2, 5)
        x = 610 + i * 56
        c.rect(x, 374, 44, 52, fill=TEAL_SOFT if selected else WHITE,
               stroke=TEAL if selected else DIM_BORDER, stroke_w=2.2, rx=6)
        if selected:
            c.circle(x + 22, 400, 6, fill=ORANGE)
    c.text(800, 477, "Random frame sampling", size=26, weight=700, color=NAVY, anchor="middle")
    c.polyline_arrow([(1035, 400), (1110, 400)], color=TEAL, stroke_w=3.2)
    for dx, dy in ((12, -12), (6, -6), (0, 0)):
        c.rect(1172 + dx, 376 + dy, 64, 48, fill=WHITE, stroke=ORANGE, stroke_w=2.4, rx=6)
    c.text(1210, 477, "100 frames", size=26, weight=700, color=NAVY, anchor="middle")

    # Symmetric training and held-out test counts.
    card_y, card_h, card_w = 550, 266, 502
    for x, label, count, color, pill_w in (
        (278, "11 Train", "1,100", TEAL, 186),
        (820, "1 Test", "100", ORANGE, 168),
    ):
        center = x + card_w / 2
        c.white_card(x, card_y, card_w, card_h, stroke=color, stroke_w=2.8, rx=24, shadow=True)
        c.pill(center, card_y + 50, pill_w, 44, label, fill=color, stroke=None, text_color=WHITE, size=21)
        c.text(center, card_y + 168, count, size=72, weight=700, color=NAVY if color == TEAL else ORANGE, anchor="middle")
        c.text(center, card_y + 220, "frames", size=28, weight=700, color=SLATE, anchor="middle")

    return c.save(OUT_DIR / "01_video_collection.svg")


# ----------------------------------------------------------------------
# 02 — Real Challenging Samples + Annotation Schema and Distance Estimates
# ----------------------------------------------------------------------


def build_02_video_samples_and_labels() -> Path:
    c = SvgCanvas(
        title="Dataset: Airport Footage",
        fit_below_title=True,
        aria_label=(
            "Four real Waterloo Airport video frames showing clear, cropped, distant, and blurry signs, "
            "annotated with bounding boxes, arrows or gate numbers 1 to 6, three distance bands "
            "(near: under 5m, medium: 5 to 15m, far: over 15m), estimated visually."
        ),
    )

    # Left 2x2 Panel: 4 Real Waterloo Airport Frames
    c.mint_panel(55, 52, 824, 796, rx=28)

    # Frame specs: (path, label, accent_color, x, y, img_y_offset_frac)
    tile_w, tile_h = 370, 360
    tiles = [
        (FRAME_CLEAR, "Clear", TEAL, 88, 86, 0.08),
        (FRAME_CROPPED, "Cropped", ORANGE, 478, 86, 0.02),
        (FRAME_DISTANT, "Distant", TEAL, 88, 464, 0.28),
        (FRAME_BLURRY, "Blurry", ORANGE, 478, 464, 0.0),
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

    # Right Panel: Annotation Schema with visually estimated distance bands.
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

    # Four annotation chips, followed by the distance-estimation footnote.
    rows = [
        ("bbox", "Bounding Box", 308),
        ("arrow_left", "← ↑ →", 414),
        ("3", "Gate Number", 520),
        ("distance", "Near · Medium · Far*", 626),
    ]
    for icon_name, label, ry in rows:
        rh = 90
        cy = ry + rh / 2
        c.white_card(968, ry, 541, rh, stroke=TEAL, stroke_w=2.6, rx=20)
        if icon_name == "3":
            c.circle(1038, cy, 30, fill=TEAL)
            c.text(1038, cy + 13, "3", size=38, weight=700, color=WHITE, anchor="middle")
        else:
            c.icon_badge(1038, cy, 30, icon_name, fill=TEAL, icon_scale=1.1)
        c.text(1094, cy + 10, label, size=29, weight=700, color=NAVY, anchor="start")

    c.text(968, 797, "*Near: <5m; Medium: 5–15m; Far: >15m. Distances estimated visually.", size=14, color=SLATE)

    return c.save(OUT_DIR / "02_video_samples_and_labels.svg")


# ----------------------------------------------------------------------
# 03 — Class Counts (Train) & Distance Skew (Held-Out Test)
# ----------------------------------------------------------------------


def build_03_video_distribution() -> Path:
    c = SvgCanvas(
        title="Airport layout creates severe class and distance skew",
        fit_below_title=True,
        aria_label=(
            "Training positives total 417 washroom, 278 restaurant, and 344 gate signs. "
            "Held-out test distance bands reveal severe skew: washroom 28 near, 28 medium, 10 far; "
            "restaurant 13 near, 11 medium, 0 far; gate 0 near, 8 medium, 8 far."
        ),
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
