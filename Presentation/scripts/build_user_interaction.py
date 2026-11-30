"""Generate Section 2 (User Interaction — 4 steps) in BOTH photo/ and vector/ variants.

Walkthrough scenario: Passenger asks "Find a restaurant" at Waterloo International
Airport (YKF). Left stage shows the passenger/phone experience; right stage shows
the identical 4-subsystem minimap highlighting only the active subsystems.
"""

from __future__ import annotations

from pathlib import Path

from svg_kit import (
    APP_BLUE,
    APP_RED,
    DIM_BORDER,
    DIM_FILL,
    DIM_TEXT,
    MINT_BG,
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
    if level == "low":
        arcs = [(18, 52, 3.2, 0.9), (34, 72, 2.4, 0.45)]
        col = TEAL
    else:
        arcs = [(18, 66, 4.6, 1.0), (36, 94, 4.0, 0.85), (54, 120, 3.2, 0.55)]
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

    # Clean architectural background (ceiling, walls, floor perspective)
    c.add(f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{sh:.1f}" fill="#E9F0EE"/>')
    # Ceiling trusses
    c.add(f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{sh * 0.42:.1f}" fill="#DCE6E4"/>')
    for i in range(4):
        ly = sy + 28 + i * 48
        c.add(f'<line x1="{sx:.1f}" y1="{ly:.1f}" x2="{sx + sw:.1f}" y2="{ly:.1f}" stroke="#C5D4D1" stroke-width="2"/>')
    # Floor trapezoid
    fy = sy + sh * 0.62
    c.add(f'<rect x="{sx:.1f}" y="{fy:.1f}" width="{sw:.1f}" height="{sh - sh * 0.62:.1f}" fill="#E5DFD3"/>')
    c.add(
        f'<polygon points="{sx + sw * 0.34:.1f},{fy:.1f} {sx + sw * 0.66:.1f},{fy:.1f} '
        f'{sx + sw * 0.95:.1f},{sy + sh:.1f} {sx + sw * 0.05:.1f},{sy + sh:.1f}" fill="#EFE9DD"/>'
    )
    # Subtle terminal background accents (seating & gate screen silhouette)
    c.add(f'<rect x="{sx + sw * 0.08:.1f}" y="{fy - 68:.1f}" width="{sw * 0.24:.1f}" height="68" rx="4" fill="#2A3A54" opacity="0.22"/>')
    c.add(f'<rect x="{sx + sw * 0.54:.1f}" y="{fy - 92:.1f}" width="{sw * 0.16:.1f}" height="28" rx="4" fill="#3F8080" opacity="0.35"/>')

    # Hanging stacked airport sign board (Washrooms ↑ / Restaurant ←)
    bw = 236 * sign_scale
    row_h = 40 * sign_scale
    bh = row_h * 2 + 4 * sign_scale
    bx = sign_cx - bw / 2
    by = sign_cy - bh / 2

    # Hanging rods from ceiling
    c.add(f'<line x1="{bx + 28 * sign_scale:.1f}" y1="{sy:.1f}" x2="{bx + 28 * sign_scale:.1f}" y2="{by:.1f}" stroke="#7F919A" stroke-width="2"/>')
    c.add(f'<line x1="{bx + bw - 28 * sign_scale:.1f}" y1="{sy:.1f}" x2="{bx + bw - 28 * sign_scale:.1f}" y2="{by:.1f}" stroke="#7F919A" stroke-width="2"/>')

    # Sign body
    c.add(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{5 * sign_scale:.1f}" fill="#1E2530"/>')
    c.add(f'<line x1="{bx:.1f}" y1="{by + row_h + 2 * sign_scale:.1f}" x2="{bx + bw:.1f}" y2="{by + row_h + 2 * sign_scale:.1f}" stroke="#445163" stroke-width="1.5"/>')

    # Row 1: Washrooms ↑
    r1y = by + row_h * 0.5
    c.add(f'<circle cx="{bx + 22 * sign_scale:.1f}" cy="{r1y:.1f}" r="{11 * sign_scale:.1f}" fill="{WHITE}"/>')
    c.icon("arrow_up", bx + 22 * sign_scale, r1y, color="#1E2530", scale=0.45 * sign_scale, stroke_w=3.2)
    c.text(bx + 44 * sign_scale, r1y + 5.5 * sign_scale, "Washrooms", size=16 * sign_scale, weight=700, color=WHITE, anchor="start")

    # Row 2: Restaurant ←
    r2_top = by + row_h + 4 * sign_scale
    r2y = r2_top + row_h * 0.5
    c.add(f'<circle cx="{bx + 22 * sign_scale:.1f}" cy="{r2y:.1f}" r="{11 * sign_scale:.1f}" fill="{WHITE}"/>')
    c.icon("arrow_left", bx + 22 * sign_scale, r2y, color="#1E2530", scale=0.45 * sign_scale, stroke_w=3.2)
    c.text(bx + 44 * sign_scale, r2y + 5.5 * sign_scale, "Restaurant", size=16 * sign_scale, weight=700, color=WHITE, anchor="start")

    c.add("</g>")
    return bx, r2_top, bw, row_h


def draw_person_silhouette(c: SvgCanvas, cx: float, bottom_y: float, facing: str = "right", scale: float = 1.0) -> None:
    """Clean, friendly editorial vector passenger silhouette holding a smartphone."""
    s = scale
    # Head
    c.circle(cx, bottom_y - 220 * s, 32 * s, fill=NAVY)
    # Torso (rounded coat/shoulders)
    c.add(
        f'<path d="M{cx - 48 * s:.1f} {bottom_y:.1f} '
        f'L{cx - 44 * s:.1f} {bottom_y - 142 * s:.1f} '
        f'Q{cx - 42 * s:.1f} {bottom_y - 176 * s:.1f} {cx:.1f} {bottom_y - 176 * s:.1f} '
        f'Q{cx + 42 * s:.1f} {bottom_y - 176 * s:.1f} {cx + 44 * s:.1f} {bottom_y - 142 * s:.1f} '
        f'L{cx + 48 * s:.1f} {bottom_y:.1f} Z" fill="{NAVY}"/>'
    )
    # Extended arm holding phone
    dir_sign = 1 if facing == "right" else -1
    hand_x = cx + dir_sign * 92 * s
    hand_y = bottom_y - 122 * s
    c.add(
        f'<path d="M{cx + dir_sign * 34 * s:.1f} {bottom_y - 142 * s:.1f} '
        f'Q{cx + dir_sign * 66 * s:.1f} {bottom_y - 110 * s:.1f} {hand_x:.1f} {hand_y:.1f}" '
        f'fill="none" stroke="{NAVY}" stroke-width="{20 * s:.1f}" stroke-linecap="round"/>'
    )
    # Phone in hand
    c.rect(hand_x - 12 * s, hand_y - 34 * s, 24 * s, 46 * s, fill=TEAL, stroke=WHITE, stroke_w=2.4, rx=5 * s)


def draw_reticle(c: SvgCanvas, cx: float, cy: float, w: float, h: float, color: str, locked: bool = False) -> None:
    """Draw the 24% centering zone reticle inside the phone viewport."""
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    if locked:
        c.rect(x0, y0, w, h, fill=ORANGE, stroke=ORANGE, stroke_w=3.2, rx=10, opacity=0.16)
        c.rect(x0, y0, w, h, fill="none", stroke=ORANGE, stroke_w=3.4, rx=10)
    else:
        c.rect(x0, y0, w, h, fill="none", stroke=color, stroke_w=2.4, rx=10, dash="8 6")
    # Crisp corner brackets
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
        aria_label=(
            "Step 1 User Query: Passenger taps once and says Find a restaurant. "
            "Language and Orchestration are active on the subsystem map."
        )
    )
    c.draw_step_bar(1)

    # Left stage panel
    c.mint_panel(55, 114, 920, 744, rx=28)

    if variant == "photo":
        # iPhone mockup showing See2Hear's real accessible full-screen UI
        px, py = 120, 188
        sx, sy, sw, sh = draw_phone_frame(c, px, py, w=330, h=564)
        # Actual See2Hear full-screen high-contrast active button (crimson red when listening)
        c.rect(sx, sy, sw, sh, fill=APP_RED, rx=30)
        draw_phone_notch(c, sx, sy, sw)
        c.text(sx + sw / 2, sy + 245, "Stop", size=54, weight=700, color=WHITE, anchor="middle")
        c.text(sx + sw / 2, sy + 298, "Listening for", size=22, weight=400, color=WHITE, anchor="middle", opacity=0.92)
        c.text(sx + sw / 2, sy + 328, "your request", size=22, weight=400, color=WHITE, anchor="middle", opacity=0.92)
        # Subtle pulsing mic circle inside screen
        c.circle(sx + sw / 2, sy + 422, 42, fill=WHITE, opacity=0.16)
        c.icon("mic", sx + sw / 2, sy + 422, color=WHITE, scale=1.25, stroke_w=3.0)
        c.text(sx + sw / 2, sy + 508, "Full-screen tap button", size=14.5, weight=700, color=WHITE, anchor="middle", opacity=0.72)

        # Right side of left panel: Spoken bubble -> Confirmed pill
        # Voice wave + passenger speech bubble
        c.white_card(510, 240, 412, 166, stroke=ORANGE, stroke_w=2.6, rx=22, shadow=True)
        c.icon_badge(568, 323, 30, "mic", fill=ORANGE)
        c.text(618, 294, "PASSENGER SPEAKS", size=14, weight=700, color=TEAL, anchor="start", letter_spacing=2.0)
        c.text(618, 342, "“Find a restaurant”", size=28, weight=700, color=NAVY, anchor="start")

        # Arrow down to Confirmed card
        c.polyline_arrow([(716, 406), (716, 488)], color=ORANGE, stroke_w=3.4)

        c.dark_card(
            510,
            494,
            412,
            162,
            eyebrow="ON-DEVICE CONFIRMATION",
            title="Restaurant request ready",
            subtitle="Starting live camera search",
            accent=TEAL,
            title_size=24,
            sub_size=18,
        )
        c.icon_badge(716, 494, 24, "check", fill=TEAL, icon_scale=0.88)

        # Tap hint badge under phone
        c.pill(px + 165, 796, 260, 42, "One tap  ·  Hands-free", fill=WHITE, stroke=TEAL, text_color=NAVY, size=17)

    else:
        # Pure vector variant: Passenger silhouette + speech waves + minimalist phone card
        draw_person_silhouette(c, 226, 738, facing="right", scale=1.18)

        # Radiating voice waves from passenger toward speech bubble
        for dist, r_h, op in [(26, 20, 0.9), (46, 34, 0.65), (66, 48, 0.4)]:
            vx = 286 + dist
            vy = 472
            c.add(
                f'<path d="M{vx:.1f} {vy - r_h:.1f} Q{vx + 18:.1f} {vy:.1f} {vx:.1f} {vy + r_h:.1f}" '
                f'fill="none" stroke="{ORANGE}" stroke-width="3.6" stroke-linecap="round" opacity="{op:.2f}"/>'
            )

        # Speech bubble card
        c.white_card(448, 224, 466, 174, stroke=ORANGE, stroke_w=2.8, rx=24, shadow=True)
        c.icon_badge(514, 311, 32, "mic", fill=ORANGE)
        c.text(566, 282, "PASSENGER SPEAKS", size=14, weight=700, color=TEAL, anchor="start", letter_spacing=2.0)
        c.text(566, 332, "“Find a restaurant”", size=30, weight=700, color=NAVY, anchor="start")

        c.polyline_arrow([(681, 398), (681, 488)], color=ORANGE, stroke_w=3.4)

        # Confirmation card
        c.dark_card(
            448,
            494,
            466,
            174,
            eyebrow="REQUEST CONFIRMED",
            title="Destination: Restaurant",
            subtitle="One tap start  ·  100% offline",
            accent=TEAL,
            title_size=26,
            sub_size=18.5,
        )
        c.icon_badge(681, 494, 26, "check", fill=TEAL, icon_scale=0.92)

    # Right minimap: Language + Orchestration active
    c.draw_subsystem_minimap(
        active_nodes=["language", "orchestration"],
        active_edges=[("language", "orchestration")],
        node_subtitles={
            "language": "Listening offline",
            "vision": "Idle",
            "orchestration": "Starts search",
            "haptic": "Off",
        },
        edge_labels={("language", "orchestration"): "Request"},
    )

    out = OUT_PHOTO if variant == "photo" else OUT_VECTOR
    return c.save(out / "01_user_query.svg")


# ----------------------------------------------------------------------
# STEP 2 — USER SWEEP
# ----------------------------------------------------------------------


def build_02_user_sweep(variant: str) -> Path:
    c = SvgCanvas(
        aria_label=(
            "Step 2 User Sweep: Passenger pans the camera. Vision detects the restaurant row "
            "off-center and Haptic triggers a gentle low pulse."
        )
    )
    c.draw_step_bar(2)

    c.mint_panel(55, 114, 920, 744, rx=28)

    # Curved pan motion arc cleanly visible above the phone
    px, py, pw, ph = 216, 214, 356, 566
    c.add(
        f'<path d="M{px + 22:.1f} 190 Q{px + pw / 2:.1f} 148 {px + pw - 22:.1f} 190" '
        f'fill="none" stroke="{TEAL}" stroke-width="3.6" stroke-linecap="round" '
        f'marker-start="url(#arrow-teal)" marker-end="url(#arrow-teal)"/>'
    )
    c.pill(px + pw / 2, 152, 218, 34, "Slow camera sweep", fill=WHITE, stroke=TEAL, text_color=NAVY, size=16)

    # Gentle low haptic ripples flanking the phone
    draw_haptic_ripples(c, px, py, pw, ph, level="low")

    sx, sy, sw, sh = draw_phone_frame(c, px, py, w=pw, h=ph)

    if variant == "photo":
        # Real Waterloo Airport frame 178 (1080x1920), restaurant bbox [464, 505, 1033, 605]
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
        # Vector airport scene with stacked sign cleanly inside the right side of the screen
        bx, by, bw, bh = draw_airport_vector_scene(
            c, sx, sy, sw, sh, sign_cx=sx + sw * 0.64, sign_cy=sy + sh * 0.30, sign_scale=0.80
        )

    draw_phone_notch(c, sx, sy, sw)

    # Teal detection bounding box around Restaurant row ONLY (shows row-level isolation)
    c.rect(bx - 3, by - 3, bw + 6, bh + 6, fill=TEAL, stroke=None, rx=6, opacity=0.18)
    c.rect(bx - 3, by - 3, bw + 6, bh + 6, fill="none", stroke="#38E0C4", stroke_w=3.4, rx=6)

    # Empty center 24% target zone reticle (sign is still off-center)
    draw_reticle(c, sx + sw / 2, sy + sh / 2 + 12, sw * 0.36, sh * 0.24, color=WHITE, locked=False)

    # Clean floating callout pills on right of phone: Sign Spotted + LOW pulse
    c.white_card(668, 294, 268, 134, stroke=TEAL, stroke_w=2.4, rx=18, shadow=True)
    c.icon_badge(720, 361, 24, "eye", fill=TEAL, icon_scale=0.82)
    c.text(758, 349, "Sign spotted", size=21, weight=700, color=NAVY, anchor="start")
    c.text(758, 378, "Off-center", size=17.5, weight=400, color=SLATE, anchor="start")

    c.white_card(668, 466, 268, 134, stroke=TEAL, stroke_w=2.4, rx=18, shadow=True)
    c.icon_badge(720, 533, 24, "vibrate", fill=TEAL, icon_scale=0.82)
    c.text(758, 521, "LOW pulse", size=21, weight=700, color=TEAL, anchor="start")
    c.text(758, 550, "Keep centering", size=17.5, weight=400, color=SLATE, anchor="start")

    # Subtle connector arrow from detection box to "Sign spotted"
    c.polyline_arrow([(px + pw + 8, 361), (662, 361)], color=TEAL, stroke_w=2.6)

    # Right minimap: Orchestration + Vision (Fast) + Haptic (Low)
    c.draw_subsystem_minimap(
        active_nodes=["orchestration", "vision", "haptic"],
        active_edges=[
            ("orchestration", "vision"),
            ("vision", "orchestration"),
            ("orchestration", "haptic"),
        ],
        node_subtitles={
            "language": "Idle",
            "vision": "Fast detector",
            "orchestration": "Tracks box",
            "haptic": "LOW pulse",
        },
        edge_labels={
            ("orchestration", "haptic"): "Low",
        },
    )

    out = OUT_PHOTO if variant == "photo" else OUT_VECTOR
    return c.save(out / "02_user_sweep.svg")


# ----------------------------------------------------------------------
# STEP 3 — USER STOPS AT SIGN
# ----------------------------------------------------------------------


def build_03_user_stop(variant: str) -> Path:
    c = SvgCanvas(
        aria_label=(
            "Step 3 User Stop: Sign enters the center target zone. Orchestration triggers "
            "a strong two-second high haptic pulse while Vision reads five frames."
        )
    )
    c.draw_step_bar(3)

    c.mint_panel(55, 114, 920, 744, rx=28)

    px, py, pw, ph = 216, 214, 356, 566
    # Bold high haptic ripples flanking phone (with clean breathing room before right cards)
    draw_haptic_ripples(c, px, py, pw, ph, level="high")

    c.pill(px + pw / 2, 166, 240, 38, "Hold steady  ·  2 seconds", fill=ORANGE, stroke=None, text_color=WHITE, size=17)

    sx, sy, sw, sh = draw_phone_frame(c, px, py, w=pw, h=ph)

    if variant == "photo":
        # Real Waterloo Airport frame 159 (1080x1920), restaurant bbox [266, 567, 785, 649]
        # Scale 0.455 places bbox center (525.5, 608) dead-center in screen with zero white edges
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
        # Vector airport scene centered right on the Restaurant row
        bx, by, bw, bh = draw_airport_vector_scene(
            c, sx, sy, sw, sh, sign_cx=sx + sw / 2, sign_cy=sy + sh / 2 - 22, sign_scale=1.08
        )

    draw_phone_notch(c, sx, sy, sw)

    # Glowing Orange locked target box right on Restaurant row
    draw_reticle(c, sx + sw / 2, sy + sh / 2, max(bw + 24, sw * 0.62), max(bh + 44, sh * 0.20), color=ORANGE, locked=True)
    c.rect(bx - 3, by - 3, bw + 6, bh + 6, fill="none", stroke="#FFB347", stroke_w=3.2, rx=6)

    # Locked pill inside lower screen
    c.pill(sx + sw / 2, sy + sh - 54, 198, 38, "CENTER LOCKED", fill=NAVY, stroke=ORANGE, text_color=WHITE, size=15.5)

    # Right callout cards inside left panel: HIGH 2s pulse + 5-frame read
    c.white_card(668, 276, 268, 146, stroke=ORANGE, stroke_w=2.8, rx=18, shadow=True)
    c.icon_badge(720, 349, 25, "vibrate", fill=ORANGE, icon_scale=0.84)
    c.text(758, 336, "HIGH pulse", size=22, weight=700, color=ORANGE, anchor="start")
    c.text(758, 366, "2 s steady hold", size=17.5, weight=400, color=SLATE, anchor="start")

    c.rect(668, 456, 268, 180, fill=NAVY, rx=16)
    c.add(
        f'<path d="M676 456 A8 8 0 0 0 668 464 V628 A8 8 0 0 0 676 636 Z" fill="{ORANGE}"/>'
    )
    c.text(806, 494, "SLOW TRACK", size=13.5, weight=700, color=MUTED_ON_DARK, anchor="middle", letter_spacing=2.0)
    c.text(806, 532, "5-frame read", size=23, weight=700, color=WHITE, anchor="middle")
    c.text(806, 562, "Arrow + distance vote", size=17, weight=400, color=MUTED_ON_DARK, anchor="middle")
    # 5 miniature frame vote dots with clean breathing room below subtitle
    for i in range(5):
        dx = 740 + i * 33
        c.circle(dx, 604, 8.0, fill=ORANGE if i != 3 else MUTED_ON_DARK)

    # Right minimap: Orchestration + Vision (Slow) + Haptic (High)
    c.draw_subsystem_minimap(
        active_nodes=["orchestration", "vision", "haptic"],
        active_edges=[
            ("orchestration", "vision"),
            ("vision", "orchestration"),
            ("orchestration", "haptic"),
        ],
        node_subtitles={
            "language": "Idle",
            "vision": "Slow reader",
            "orchestration": "5-frame vote",
            "haptic": "HIGH · 2s",
        },
        edge_labels={
            ("orchestration", "haptic"): "High",
        },
    )

    out = OUT_PHOTO if variant == "photo" else OUT_VECTOR
    return c.save(out / "03_user_stop.svg")


# ----------------------------------------------------------------------
# STEP 4 — USER RECEIVES FEEDBACK
# ----------------------------------------------------------------------


def build_04_user_feedback(variant: str) -> Path:
    c = SvgCanvas(
        aria_label=(
            "Step 4 User Feedback: Haptics turns off and Language speaks the verified "
            "distance (5 to 15 meters) and direction (left arrow)."
        )
    )
    c.draw_step_bar(4)

    c.mint_panel(55, 114, 920, 744, rx=28)

    if variant == "photo":
        # Top verified real sign crop banner (frame 159 zoomed directly onto the sign board)
        cx_card, cy_card, cw_card, ch_card = 115, 160, 800, 186
        c.white_card(cx_card, cy_card, cw_card, ch_card, stroke=TEAL, stroke_w=2.4, rx=22, shadow=True)
        # Real cropped sign photo on left of banner
        ix, iy, iw, ih = cx_card + 18, cy_card + 18, 430, 150
        # Zoom onto the overhead sign [220..820, 470..680] in 1080x1920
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
        # Highlight verified Restaurant row inside the cropped photo
        rx_box = ix + (266 - 210) * sc
        ry_box = iy + (567 - 472) * sc
        rw_box = (785 - 266) * sc
        rh_box = (649 - 567) * sc
        c.rect(rx_box, ry_box, rw_box, rh_box, fill="none", stroke=ORANGE, stroke_w=3.2, rx=4)

        # Verified label on right of banner
        c.icon_badge(614, 253, 28, "check", fill=TEAL)
        c.text(658, 240, "VERIFIED SIGN", size=14, weight=700, color=TEAL, anchor="start", letter_spacing=2.0)
        c.text(658, 278, "Restaurant", size=30, weight=700, color=NAVY, anchor="start")

        # Two hero visual result badges (Distance + Direction)
        # 1. Distance badge
        c.dark_card(115, 396, 380, 236, accent=TEAL, rx=22)
        c.text(309, 444, "DISTANCE", size=15, weight=700, color=MUTED_ON_DARK, anchor="middle", letter_spacing=2.4)
        c.text(309, 534, "5 – 15 m", size=54, weight=700, color=WHITE, anchor="middle")
        c.text(309, 588, "Medium band", size=20, weight=400, color=MUTED_ON_DARK, anchor="middle")

        # 2. Direction badge
        c.dark_card(535, 396, 380, 236, accent=ORANGE, rx=22)
        c.text(729, 444, "DIRECTION", size=15, weight=700, color=MUTED_ON_DARK, anchor="middle", letter_spacing=2.4)
        c.icon_badge(729, 514, 42, "arrow_left", fill=ORANGE, icon_scale=1.55)
        c.text(729, 594, "Turn Left", size=28, weight=700, color=WHITE, anchor="middle")

        # Bottom compact audio + haptic-off strip (speaker speaks full sentence!)
        c.white_card(115, 676, 800, 128, stroke=ORANGE, stroke_w=2.4, rx=22, shadow=True)
        c.icon_badge(184, 740, 32, "speaker", fill=ORANGE)
        c.text(238, 728, "Spoken guidance playing", size=25, weight=700, color=NAVY, anchor="start")
        c.text(238, 764, "Distance & arrow announced hands-free", size=19, weight=400, color=SLATE, anchor="start")
        c.pill(804, 740, 162, 46, "Haptic OFF", fill=DIM_FILL, stroke=DIM_BORDER, text_color=SLATE, size=18)

    else:
        # Pure vector variant: Passenger turning left with sound waves + big Distance & Arrow badges
        # Left big destination arrow cue + passenger
        draw_person_silhouette(c, 315, 765, facing="left", scale=1.18)

        # Speaker waves radiating from phone in hand
        for dist, r_h, op in [(20, 18, 0.95), (38, 32, 0.7), (56, 46, 0.4)]:
            wx = 200 - dist
            wy = 610
            c.add(
                f'<path d="M{wx:.1f} {wy - r_h:.1f} Q{wx - 16:.1f} {wy:.1f} {wx:.1f} {wy + r_h:.1f}" '
                f'fill="none" stroke="{ORANGE}" stroke-width="3.6" stroke-linecap="round" opacity="{op:.2f}"/>'
            )

        # Left restaurant destination beacon (arrow curves cleanly outside passenger silhouette)
        c.white_card(94, 230, 210, 206, stroke=TEAL, stroke_w=2.6, rx=24, shadow=True)
        c.icon_badge(199, 308, 40, "restaurant", fill=TEAL, icon_scale=1.35)
        c.text(199, 394, "Restaurant", size=24, weight=700, color=NAVY, anchor="middle")
        c.polyline_arrow([(262, 514), (199, 514), (199, 444)], color=ORANGE, stroke_w=4.2, radius=14)

        # Right side of left panel: Giant visual result cards + Haptic OFF
        c.dark_card(488, 180, 434, 206, accent=TEAL, rx=22)
        c.text(709, 228, "DISTANCE", size=15, weight=700, color=MUTED_ON_DARK, anchor="middle", letter_spacing=2.4)
        c.text(709, 312, "5 – 15 m", size=54, weight=700, color=WHITE, anchor="middle")
        c.text(709, 356, "Medium band", size=19, weight=400, color=MUTED_ON_DARK, anchor="middle")

        c.dark_card(488, 424, 434, 206, accent=ORANGE, rx=22)
        c.text(709, 470, "DIRECTION", size=15, weight=700, color=MUTED_ON_DARK, anchor="middle", letter_spacing=2.4)
        c.icon_badge(709, 532, 36, "arrow_left", fill=ORANGE, icon_scale=1.35)
        c.text(709, 602, "Turn Left", size=27, weight=700, color=WHITE, anchor="middle")

        c.white_card(488, 668, 434, 114, stroke=ORANGE, stroke_w=2.4, rx=20, shadow=True)
        c.icon_badge(548, 725, 26, "speaker", fill=ORANGE)
        c.text(592, 718, "Spoken result", size=22, weight=700, color=NAVY, anchor="start")
        c.text(592, 748, "Haptic OFF", size=18, weight=700, color=SLATE, anchor="start")

    # Right minimap: Orchestration -> Language (Speak); Vision dimmed, Haptic OFF
    c.draw_subsystem_minimap(
        active_nodes=["orchestration", "language"],
        active_edges=[("orchestration", "language")],
        node_subtitles={
            "language": "Speaking result",
            "vision": "Idle",
            "orchestration": "Sends verdict",
            "haptic": "Turned OFF",
        },
        edge_labels={("orchestration", "language"): "Speak"},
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
