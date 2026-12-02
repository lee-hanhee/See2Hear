"""Generate Section 2 (User Interaction — 4 steps) in BOTH photo/ and vector/ variants.

Icon-first, <= 20 words per SVG, synced to shipped main (Guiding ramp, 2-frame agreement).
"""

from __future__ import annotations

from pathlib import Path

from svg_kit import (
    APP_BLUE,
    DIM_BORDER,
    DIM_FILL,
    NAVY,
    ORANGE,
    REPO_ROOT,
    SLATE,
    SVG_OUT,
    TEAL,
    TEAL_SOFT,
    WHITE,
    SvgCanvas,
)

FRAME_SWEEP = REPO_ROOT / "test_data" / "vision" / "frames" / "frame_000178.png"
FRAME_STOP = REPO_ROOT / "test_data" / "vision" / "frames" / "frame_000159.png"

OUT_PHOTO = SVG_OUT / "user_interaction" / "photo"
OUT_VECTOR = SVG_OUT / "user_interaction" / "vector"


# ----------------------------------------------------------------------
# Shared helpers for phone mockups, haptic waves, and vector airport art
# ----------------------------------------------------------------------


def draw_phone_frame(c: SvgCanvas, x: float, y: float, w: float = 356, h: float = 592) -> tuple[float, float, float, float]:
    """Draw a sleek iPhone bezel and return inner screen rect (sx, sy, sw, sh)."""
    c.rect(x, y, w, h, fill=NAVY, stroke="#121B2D", stroke_w=3.0, rx=42, extra='filter="url(#soft-shadow)"')
    pad = 12
    sx, sy, sw, sh = x + pad, y + pad, w - 2 * pad, h - 2 * pad
    c.rect(sx, sy, sw, sh, fill="#0D1321", rx=32)
    return sx, sy, sw, sh


def draw_phone_notch(c: SvgCanvas, sx: float, sy: float, sw: float) -> None:
    """Draw subtle Dynamic Island pill on top of screen content."""
    nw, nh = 96, 22
    c.rect(sx + (sw - nw) / 2, sy + 10, nw, nh, fill="#0B101B", rx=11)


def draw_haptic_ripples(c: SvgCanvas, px: float, py: float, pw: float, ph: float, level: str) -> None:
    """Draw clean tactile vibration arcs flanking a phone frame."""
    cy = py + ph * 0.48
    if level == "guiding":
        arcs = [(18, 52, 3.6, 0.95), (36, 76, 2.8, 0.55), (52, 96, 2.0, 0.30)]
        col = TEAL
    else:
        arcs = [(18, 66, 4.8, 1.0), (36, 94, 4.0, 0.85), (54, 120, 3.2, 0.55)]
        col = ORANGE
    for dist, half_h, sw, op in arcs:
        lx = px - dist
        rx = px + pw + dist
        c.add(
            f'<path d="M{lx:.1f} {cy - half_h:.1f} Q{lx - 18:.1f} {cy:.1f} {lx:.1f} {cy + half_h:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round" opacity="{op:.2f}"/>'
        )
        c.add(
            f'<path d="M{rx:.1f} {cy - half_h:.1f} Q{rx + 18:.1f} {cy:.1f} {rx:.1f} {cy + half_h:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round" opacity="{op:.2f}"/>'
        )


def draw_airport_vector_scene(
    c: SvgCanvas,
    sx: float,
    sy: float,
    sw: float,
    sh: float,
    sign_cx: float,
    sign_cy: float,
    sign_scale: float = 1.0,
) -> tuple[float, float, float, float]:
    """Draw a clean geometric airport terminal interior inside a clipped viewport.

    Returns the bounding box (rx, ry, rw, rh) of the 'Restaurant' row in canvas coordinates.
    """
    cid = c.next_clip_id("airport")
    c.add_def(f'<clipPath id="{cid}"><rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{sh:.1f}" rx="30"/></clipPath>')
    c.add(f'<g clip-path="url(#{cid})">')

    # Architectural background
    c.add(f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{sh:.1f}" fill="#E9F0EE"/>')
    c.add(f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{sh * 0.42:.1f}" fill="#DCE6E4"/>')
    for i in range(4):
        ly = sy + 28 + i * 48
        c.add(f'<line x1="{sx:.1f}" y1="{ly:.1f}" x2="{sx + sw:.1f}" y2="{ly:.1f}" stroke="#C5D4D1" stroke-width="2"/>')
    fy = sy + sh * 0.62
    c.add(f'<rect x="{sx:.1f}" y="{fy:.1f}" width="{sw:.1f}" height="{sh - sh * 0.62:.1f}" fill="#E5DFD3"/>')
    c.add(
        f'<polygon points="{sx + sw * 0.34:.1f},{fy:.1f} {sx + sw * 0.66:.1f},{fy:.1f} '
        f'{sx + sw * 0.95:.1f},{sy + sh:.1f} {sx + sw * 0.05:.1f},{sy + sh:.1f}" fill="#EFE9DD"/>'
    )
    c.add(f'<rect x="{sx + sw * 0.08:.1f}" y="{fy - 68:.1f}" width="{sw * 0.24:.1f}" height="68" rx="4" fill="#2A3A54" opacity="0.22"/>')
    c.add(f'<rect x="{sx + sw * 0.54:.1f}" y="{fy - 92:.1f}" width="{sw * 0.16:.1f}" height="28" rx="4" fill="#3F8080" opacity="0.35"/>')

    # Hanging stacked airport sign board (icon-based rows keep word count low!)
    bw = 236 * sign_scale
    row_h = 42 * sign_scale
    bh = row_h * 2 + 4 * sign_scale
    bx = sign_cx - bw / 2
    by = sign_cy - bh / 2

    c.add(f'<line x1="{bx + 28 * sign_scale:.1f}" y1="{sy:.1f}" x2="{bx + 28 * sign_scale:.1f}" y2="{by:.1f}" stroke="#7F919A" stroke-width="2"/>')
    c.add(f'<line x1="{bx + bw - 28 * sign_scale:.1f}" y1="{sy:.1f}" x2="{bx + bw - 28 * sign_scale:.1f}" y2="{by:.1f}" stroke="#7F919A" stroke-width="2"/>')

    c.add(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{5 * sign_scale:.1f}" fill="#1E2530"/>')
    c.add(f'<line x1="{bx:.1f}" y1="{by + row_h + 2 * sign_scale:.1f}" x2="{bx + bw:.1f}" y2="{by + row_h + 2 * sign_scale:.1f}" stroke="#445163" stroke-width="1.5"/>')

    # Row 1: Washrooms ↑
    r1y = by + row_h * 0.5
    c.add(f'<circle cx="{bx + 22 * sign_scale:.1f}" cy="{r1y:.1f}" r="{11 * sign_scale:.1f}" fill="{WHITE}"/>')
    c.icon("arrow_up", bx + 22 * sign_scale, r1y, color="#1E2530", scale=0.45 * sign_scale, stroke_w=3.2)
    c.icon("washroom", bx + 56 * sign_scale, r1y, color=WHITE, scale=0.72 * sign_scale, stroke_w=2.4)
    c.add(f'<line x1="{bx + 82 * sign_scale:.1f}" y1="{r1y:.1f}" x2="{bx + 210 * sign_scale:.1f}" y2="{r1y:.1f}" stroke="#8DA0B8" stroke-width="{6 * sign_scale:.1f}" stroke-linecap="round"/>')

    # Row 2: Restaurant ←
    r2_top = by + row_h + 4 * sign_scale
    r2y = r2_top + row_h * 0.5
    c.add(f'<circle cx="{bx + 22 * sign_scale:.1f}" cy="{r2y:.1f}" r="{11 * sign_scale:.1f}" fill="{WHITE}"/>')
    c.icon("arrow_left", bx + 22 * sign_scale, r2y, color="#1E2530", scale=0.45 * sign_scale, stroke_w=3.2)
    c.icon("restaurant", bx + 56 * sign_scale, r2y, color=WHITE, scale=0.72 * sign_scale, stroke_w=2.4)
    c.text(bx + 80 * sign_scale, r2y + 5.5 * sign_scale, "Restaurant", size=16 * sign_scale, weight=700, color=WHITE, anchor="start")

    c.add("</g>")
    return bx, r2_top, bw, row_h


def draw_person_silhouette(c: SvgCanvas, cx: float, bottom_y: float, facing: str = "right", scale: float = 1.0) -> None:
    """Clean, friendly editorial vector passenger silhouette holding a smartphone."""
    s = scale
    c.circle(cx, bottom_y - 220 * s, 32 * s, fill=NAVY)
    c.add(
        f'<path d="M{cx - 48 * s:.1f} {bottom_y:.1f} '
        f'L{cx - 44 * s:.1f} {bottom_y - 142 * s:.1f} '
        f'Q{cx - 42 * s:.1f} {bottom_y - 176 * s:.1f} {cx:.1f} {bottom_y - 176 * s:.1f} '
        f'Q{cx + 42 * s:.1f} {bottom_y - 176 * s:.1f} {cx + 44 * s:.1f} {bottom_y - 142 * s:.1f} '
        f'L{cx + 48 * s:.1f} {bottom_y:.1f} Z" fill="{NAVY}"/>'
    )
    dir_sign = 1 if facing == "right" else -1
    hand_x = cx + dir_sign * 92 * s
    hand_y = bottom_y - 122 * s
    c.add(
        f'<path d="M{cx + dir_sign * 34 * s:.1f} {bottom_y - 142 * s:.1f} '
        f'Q{cx + dir_sign * 66 * s:.1f} {bottom_y - 110 * s:.1f} {hand_x:.1f} {hand_y:.1f}" '
        f'fill="none" stroke="{NAVY}" stroke-width="{20 * s:.1f}" stroke-linecap="round"/>'
    )
    c.rect(hand_x - 12 * s, hand_y - 34 * s, 24 * s, 46 * s, fill=TEAL, stroke=WHITE, stroke_w=2.4, rx=5 * s)


def draw_reticle(c: SvgCanvas, cx: float, cy: float, w: float, h: float, color: str, locked: bool = False) -> None:
    """Draw the 24% centering zone reticle inside the phone viewport."""
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    if locked:
        c.rect(x0, y0, w, h, fill=ORANGE, stroke=ORANGE, stroke_w=3.2, rx=10, opacity=0.16)
        c.rect(x0, y0, w, h, fill="none", stroke=ORANGE, stroke_w=3.4, rx=10)
    else:
        c.rect(x0, y0, w, h, fill="none", stroke=color, stroke_w=2.4, rx=10, dash="8 6")
    L = 16
    col = ORANGE if locked else color
    sw = 4.2 if locked else 3.0
    corners = [
        f"M{x0:.1f} {y0 + L:.1f} V{y0:.1f} H{x0 + L:.1f}",
        f"M{x1 - L:.1f} {y0:.1f} H{x1:.1f} V{y0 + L:.1f}",
        f"M{x1:.1f} {y1 - L:.1f} V{y1:.1f} H{x1 - L:.1f}",
        f"M{x0 + L:.1f} {y1:.1f} H{x0:.1f} V{y1 - L:.1f}",
    ]
    c.add(f'<path d="{" ".join(corners)}" fill="none" stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round"/>')


# ----------------------------------------------------------------------
# STEP 1 — USER QUERY
# ----------------------------------------------------------------------


def build_01_user_query(variant: str) -> Path:
    c = SvgCanvas(
        title="Step 1 — Query: One tap captures spoken intent",
        aria_label=(
            "Step 1 User Query: Passenger taps once and says Find a restaurant. "
            "Language and Orchestration are active on the subsystem map."
        ),
    )
    c.draw_step_bar(1)
    c.mint_panel(55, 114, 920, 744, rx=28)

    if variant == "photo":
        px, py = 120, 176
        sx, sy, sw, sh = draw_phone_frame(c, px, py, w=330, h=564)
        c.rect(sx, sy, sw, sh, fill=APP_BLUE, rx=30)
        draw_phone_notch(c, sx, sy, sw)
        c.text(sx + sw / 2, sy + 244, "Start", size=58, weight=700, color=WHITE, anchor="middle")
        c.circle(sx + sw / 2, sy + 368, 48, fill=WHITE, opacity=0.18)
        c.icon("mic", sx + sw / 2, sy + 368, color=WHITE, scale=1.45, stroke_w=3.0)

        # Speech bubble card
        c.white_card(510, 240, 412, 166, stroke=ORANGE, stroke_w=2.6, rx=22, shadow=True)
        c.icon_badge(572, 323, 32, "mic", fill=ORANGE, icon_scale=1.1)
        c.text(624, 333, "“Find a restaurant”", size=29, weight=700, color=NAVY, anchor="start")

        c.polyline_arrow([(716, 406), (716, 492)], color=ORANGE, stroke_w=3.6)

        # Confirmed destination card
        c.dark_card(510, 498, 412, 160, accent=TEAL, rx=20)
        c.icon_badge(716, 498, 26, "check", fill=TEAL, icon_scale=0.92)
        c.icon_badge(592, 582, 30, "restaurant", fill=TEAL, icon_scale=1.1)
        c.text(644, 593, "Restaurant", size=32, weight=700, color=WHITE, anchor="start")

        # 1 Tap pill under phone
        c.rect(px + 75, 766, 180, 48, fill=WHITE, stroke=TEAL, stroke_w=2.2, rx=24)
        c.icon("tap", px + 114, 790, color=TEAL, scale=0.95, stroke_w=2.4)
        c.text(px + 184, 797, "1 Tap", size=20, weight=700, color=NAVY, anchor="middle")

    else:
        draw_person_silhouette(c, 226, 738, facing="right", scale=1.18)
        for dist, r_h, op in [(26, 20, 0.9), (46, 34, 0.65), (66, 48, 0.4)]:
            vx = 286 + dist
            vy = 472
            c.add(
                f'<path d="M{vx:.1f} {vy - r_h:.1f} Q{vx + 18:.1f} {vy:.1f} {vx:.1f} {vy + r_h:.1f}" '
                f'fill="none" stroke="{ORANGE}" stroke-width="3.6" stroke-linecap="round" opacity="{op:.2f}"/>'
            )

        c.white_card(448, 224, 466, 174, stroke=ORANGE, stroke_w=2.8, rx=24, shadow=True)
        c.icon_badge(514, 311, 34, "mic", fill=ORANGE, icon_scale=1.15)
        c.text(570, 321, "“Find a restaurant”", size=31, weight=700, color=NAVY, anchor="start")

        c.polyline_arrow([(681, 398), (681, 492)], color=ORANGE, stroke_w=3.6)

        c.dark_card(448, 498, 466, 174, accent=TEAL, rx=22)
        c.icon_badge(681, 498, 26, "check", fill=TEAL, icon_scale=0.95)
        c.icon_badge(546, 588, 32, "restaurant", fill=TEAL, icon_scale=1.15)
        c.text(602, 599, "Restaurant", size=34, weight=700, color=WHITE, anchor="start")

        c.rect(584, 718, 194, 48, fill=WHITE, stroke=TEAL, stroke_w=2.2, rx=24)
        c.icon("wifi_off", 626, 742, color=TEAL, scale=0.95, stroke_w=2.4)
        c.text(704, 749, "Offline", size=20, weight=700, color=NAVY, anchor="middle")

    c.draw_subsystem_minimap(
        active_nodes=["language", "orchestration"],
        active_edges=[("language", "orchestration")],
    )

    out = OUT_PHOTO if variant == "photo" else OUT_VECTOR
    return c.save(out / "01_user_query.svg")


# ----------------------------------------------------------------------
# STEP 2 — USER SWEEP (Ramping Guiding Haptics)
# ----------------------------------------------------------------------


def build_02_user_sweep(variant: str) -> Path:
    c = SvgCanvas(
        title="Step 2 — Sweep: Sign detection scales guiding haptics",
        aria_label=(
            "Step 2 User Sweep: Passenger pans the camera. Vision spots the restaurant row "
            "off-center and Haptic triggers a closeness-ramping Guiding pulse."
        ),
    )
    c.draw_step_bar(2)
    c.mint_panel(55, 114, 920, 744, rx=28)

    px, py, pw, ph = 216, 214, 356, 566
    c.add(
        f'<path d="M{px + 22:.1f} 190 Q{px + pw / 2:.1f} 148 {px + pw - 22:.1f} 190" '
        f'fill="none" stroke="{TEAL}" stroke-width="3.6" stroke-linecap="round" '
        f'marker-start="url(#arrow-teal)" marker-end="url(#arrow-teal)"/>'
    )
    c.pill(px + pw / 2, 152, 138, 34, "Sweep", fill=WHITE, stroke=TEAL, text_color=NAVY, size=17)

    draw_haptic_ripples(c, px, py, pw, ph, level="guiding")
    sx, sy, sw, sh = draw_phone_frame(c, px, py, w=pw, h=ph)

    if variant == "photo":
        scale = sw / 1080.0
        img_w = sw
        img_h = 1920.0 * scale
        img_x = sx
        img_y = sy + (sh - img_h) / 2.0
        c.embed_image(FRAME_SWEEP, sx, sy, sw, sh, rx=30, img_x=img_x, img_y=img_y, img_w=img_w, img_h=img_h)
        bx = img_x + 464 * scale
        by = img_y + 505 * scale
        bw = (1033 - 464) * scale
        bh = (605 - 505) * scale
    else:
        bx, by, bw, bh = draw_airport_vector_scene(
            c, sx, sy, sw, sh, sign_cx=sx + sw * 0.64, sign_cy=sy + sh * 0.30, sign_scale=0.80
        )

    draw_phone_notch(c, sx, sy, sw)

    c.rect(bx - 3, by - 3, bw + 6, bh + 6, fill=TEAL, stroke=None, rx=6, opacity=0.18)
    c.rect(bx - 3, by - 3, bw + 6, bh + 6, fill="none", stroke="#38E0C4", stroke_w=3.4, rx=6)
    draw_reticle(c, sx + sw / 2, sy + sh / 2 + 12, sw * 0.36, sh * 0.24, color=WHITE, locked=False)

    # Right callout cards: Spotted + Guiding (with mini ascending intensity bars)
    c.white_card(668, 294, 268, 134, stroke=TEAL, stroke_w=2.4, rx=18, shadow=True)
    c.icon_badge(724, 361, 26, "eye", fill=TEAL, icon_scale=0.92)
    c.text(768, 370, "Spotted", size=25, weight=700, color=NAVY, anchor="start")

    c.white_card(668, 466, 268, 148, stroke=TEAL, stroke_w=2.4, rx=18, shadow=True)
    c.icon_badge(724, 530, 26, "vibrate", fill=TEAL, icon_scale=0.92)
    c.text(768, 532, "Guiding", size=25, weight=700, color=TEAL, anchor="start")
    # 3 ascending mini-bars visualizing closeness ramp (10% -> 75%)
    for i, bh_bar in enumerate([12, 22, 34]):
        c.rect(770 + i * 24, 588 - bh_bar, 16, bh_bar, fill=TEAL, rx=4, opacity=0.45 + i * 0.27)

    c.polyline_arrow([(px + pw + 8, 361), (662, 361)], color=TEAL, stroke_w=2.6)

    c.draw_subsystem_minimap(
        active_nodes=["orchestration", "vision", "haptic"],
        active_edges=[
            ("orchestration", "vision"),
            ("vision", "orchestration"),
            ("orchestration", "haptic"),
        ],
    )

    out = OUT_PHOTO if variant == "photo" else OUT_VECTOR
    return c.save(out / "02_user_sweep.svg")


# ----------------------------------------------------------------------
# STEP 3 — USER STOPS AT SIGN (2-Frame Agreement + High 2s Pulse)
# ----------------------------------------------------------------------


def build_03_user_stop(variant: str) -> Path:
    c = SvgCanvas(
        title="Step 3 — Stop: Two sightings lock a read",
        aria_label=(
            "Step 3 User Stop: Sign enters the center zone. Orchestration triggers "
            "a 2-second High haptic pulse while Vision verifies 2/2 frame agreement."
        ),
    )
    c.draw_step_bar(3)
    c.mint_panel(55, 114, 920, 744, rx=28)

    px, py, pw, ph = 216, 214, 356, 566
    draw_haptic_ripples(c, px, py, pw, ph, level="high")

    # Top lock pill: icon + "2s Hold"
    c.rect(px + pw / 2 - 96, 146, 192, 42, fill=ORANGE, rx=21)
    c.icon("lock", px + pw / 2 - 58, 167, color=WHITE, scale=0.85, stroke_w=2.6)
    c.text(px + pw / 2 + 12, 174, "2s Hold", size=19, weight=700, color=WHITE, anchor="middle")

    sx, sy, sw, sh = draw_phone_frame(c, px, py, w=pw, h=ph)

    if variant == "photo":
        scale = 0.455
        img_w = 1080.0 * scale
        img_h = 1920.0 * scale
        img_x = sx + sw / 2.0 - 525.5 * scale
        img_y = sy + sh / 2.0 - 608.0 * scale
        c.embed_image(FRAME_STOP, sx, sy, sw, sh, rx=30, img_x=img_x, img_y=img_y, img_w=img_w, img_h=img_h)
        bx = img_x + 266 * scale
        by = img_y + 567 * scale
        bw = (785 - 266) * scale
        bh = (649 - 567) * scale
    else:
        bx, by, bw, bh = draw_airport_vector_scene(
            c, sx, sy, sw, sh, sign_cx=sx + sw / 2, sign_cy=sy + sh / 2 - 22, sign_scale=1.08
        )

    draw_phone_notch(c, sx, sy, sw)

    draw_reticle(c, sx + sw / 2, sy + sh / 2, max(bw + 24, sw * 0.62), max(bh + 44, sh * 0.20), color=ORANGE, locked=True)
    c.rect(bx - 3, by - 3, bw + 6, bh + 6, fill="none", stroke="#FFB347", stroke_w=3.2, rx=6)

    # Right callout cards: High · 2s + 2/2 agreement dots
    c.white_card(668, 286, 268, 134, stroke=ORANGE, stroke_w=2.8, rx=18, shadow=True)
    c.icon_badge(724, 353, 26, "vibrate", fill=ORANGE, icon_scale=0.92)
    c.text(768, 362, "High · 2s", size=25, weight=700, color=ORANGE, anchor="start")

    c.rect(668, 456, 268, 176, fill=NAVY, rx=18)
    c.add(f'<path d="M676 456 A8 8 0 0 0 668 464 V624 A8 8 0 0 0 676 632 Z" fill="{ORANGE}"/>')
    c.text(806, 514, "2 / 2", size=34, weight=700, color=WHITE, anchor="middle")
    # 2 bold sighting agreement circles (synced to SightingStreak.length = 2)
    c.icon_badge(768, 578, 20, "check", fill=ORANGE, icon_scale=0.72)
    c.icon_badge(844, 578, 20, "check", fill=ORANGE, icon_scale=0.72)

    c.draw_subsystem_minimap(
        active_nodes=["orchestration", "vision", "haptic"],
        active_edges=[
            ("orchestration", "vision"),
            ("vision", "orchestration"),
            ("orchestration", "haptic"),
        ],
    )

    out = OUT_PHOTO if variant == "photo" else OUT_VECTOR
    return c.save(out / "03_user_stop.svg")


# ----------------------------------------------------------------------
# STEP 4 — USER RECEIVES FEEDBACK
# ----------------------------------------------------------------------


def build_04_user_feedback(variant: str) -> Path:
    c = SvgCanvas(
        title="Step 4 — Feedback: Speech delivers distance and direction",
        aria_label=(
            "Step 4 User Feedback: Haptics turns off and Language speaks the verified "
            "distance (5 to 15 meters) and direction (left arrow)."
        ),
    )
    c.draw_step_bar(4)
    c.mint_panel(55, 114, 920, 744, rx=28)

    if variant == "photo":
        cx_card, cy_card, cw_card, ch_card = 115, 160, 800, 186
        c.white_card(cx_card, cy_card, cw_card, ch_card, stroke=TEAL, stroke_w=2.4, rx=22, shadow=True)
        ix, iy, iw, ih = cx_card + 18, cy_card + 18, 430, 150
        sc = iw / 640.0
        c.embed_image(
            FRAME_STOP,
            ix,
            iy,
            iw,
            ih,
            rx=14,
            img_x=ix - 210 * sc,
            img_y=iy - 472 * sc,
            img_w=1080 * sc,
            img_h=1920 * sc,
        )
        rx_box = ix + (266 - 210) * sc
        ry_box = iy + (567 - 472) * sc
        rw_box = (785 - 266) * sc
        rh_box = (649 - 567) * sc
        c.rect(rx_box, ry_box, rw_box, rh_box, fill="none", stroke=ORANGE, stroke_w=3.2, rx=4)

        c.icon_badge(618, 253, 30, "check", fill=TEAL, icon_scale=1.05)
        c.text(666, 263, "Restaurant", size=32, weight=700, color=NAVY, anchor="start")

        # Distance hero badge
        c.dark_card(115, 396, 380, 236, accent=TEAL, rx=22)
        c.icon("distance", 309, 456, color=TEAL, scale=1.35, stroke_w=2.6)
        c.text(309, 558, "5–15 m", size=54, weight=700, color=WHITE, anchor="middle")

        # Direction hero badge
        c.dark_card(535, 396, 380, 236, accent=ORANGE, rx=22)
        c.icon_badge(729, 492, 44, "arrow_left", fill=ORANGE, icon_scale=1.6)
        c.text(729, 588, "Left", size=34, weight=700, color=WHITE, anchor="middle")

        # Bottom audio + haptic-off strip
        c.white_card(115, 676, 800, 128, stroke=ORANGE, stroke_w=2.4, rx=22, shadow=True)
        c.icon_badge(190, 740, 34, "speaker", fill=ORANGE, icon_scale=1.15)
        # Visual audio waveform bars (replaces text sentence)
        for i, h_bar in enumerate([22, 44, 62, 38, 56, 30, 48, 26, 40, 20]):
            c.rect(264 + i * 24, 740 - h_bar / 2, 12, h_bar, fill=ORANGE, rx=6, opacity=0.85)
        c.pill(796, 740, 176, 48, "Haptic OFF", fill=DIM_FILL, stroke=DIM_BORDER, text_color=SLATE, size=19)

    else:
        draw_person_silhouette(c, 315, 765, facing="left", scale=1.18)
        for dist, r_h, op in [(20, 18, 0.95), (38, 32, 0.7), (56, 46, 0.4)]:
            wx = 200 - dist
            wy = 610
            c.add(
                f'<path d="M{wx:.1f} {wy - r_h:.1f} Q{wx - 16:.1f} {wy:.1f} {wx:.1f} {wy + r_h:.1f}" '
                f'fill="none" stroke="{ORANGE}" stroke-width="3.6" stroke-linecap="round" opacity="{op:.2f}"/>'
            )

        c.white_card(94, 230, 210, 206, stroke=TEAL, stroke_w=2.6, rx=24, shadow=True)
        c.icon_badge(199, 308, 40, "restaurant", fill=TEAL, icon_scale=1.35)
        c.text(199, 394, "Restaurant", size=24, weight=700, color=NAVY, anchor="middle")
        c.polyline_arrow([(262, 514), (199, 514), (199, 444)], color=ORANGE, stroke_w=4.2, radius=14)

        c.dark_card(488, 180, 434, 206, accent=TEAL, rx=22)
        c.icon("distance", 709, 238, color=TEAL, scale=1.3, stroke_w=2.6)
        c.text(709, 336, "5–15 m", size=54, weight=700, color=WHITE, anchor="middle")

        c.dark_card(488, 424, 434, 206, accent=ORANGE, rx=22)
        c.icon_badge(709, 502, 38, "arrow_left", fill=ORANGE, icon_scale=1.4)
        c.text(709, 592, "Left", size=32, weight=700, color=WHITE, anchor="middle")

        c.white_card(488, 668, 434, 114, stroke=ORANGE, stroke_w=2.4, rx=20, shadow=True)
        c.icon_badge(550, 725, 28, "speaker", fill=ORANGE, icon_scale=1.05)
        for i, h_bar in enumerate([18, 36, 48, 28, 40, 20]):
            c.rect(602 + i * 18, 725 - h_bar / 2, 10, h_bar, fill=ORANGE, rx=5, opacity=0.85)
        c.pill(816, 725, 156, 44, "Haptic OFF", fill=DIM_FILL, stroke=DIM_BORDER, text_color=SLATE, size=18)

    c.draw_subsystem_minimap(
        active_nodes=["orchestration", "language"],
        active_edges=[("orchestration", "language")],
    )

    out = OUT_PHOTO if variant == "photo" else OUT_VECTOR
    return c.save(out / "04_user_feedback.svg")


def build_all() -> list[Path]:
    outputs: list[Path] = []
    for variant in ("photo", "vector"):
        outputs.extend(
            [
                build_01_user_query(variant),
                build_02_user_sweep(variant),
                build_03_user_stop(variant),
                build_04_user_feedback(variant),
            ]
        )
    return outputs


if __name__ == "__main__":
    for p in build_all():
        print("Built", p)
