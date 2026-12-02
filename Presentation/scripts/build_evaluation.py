"""Generate Section 5 (Evaluation & Discussion) presentation SVGs — icon-first, embedded title header."""

from __future__ import annotations

from pathlib import Path

from svg_kit import (
    DIM_BORDER,
    DIM_FILL,
    DIM_TEXT,
    MINT_BORDER,
    MUTED_ON_DARK,
    NAVY,
    ORANGE,
    ORANGE_BORDER,
    ORANGE_SOFT,
    SLATE,
    SVG_OUT,
    TEAL,
    WHITE,
    SvgCanvas,
)

OUT_DIR = SVG_OUT / "evaluation"

# Content area below the shared title header (svg_kit draws the title at y=62, divider at y=90).
TOP, BOTTOM = 112, 860
PANEL_X, PANEL_W = 55, 1490


# ----------------------------------------------------------------------
# 01 — Live demo (GIF placed on top in Google Slides)
# ----------------------------------------------------------------------

LIVE_TITLE = "See2Hear running live"

# Live-demo GIF slot (Presentation/gif/evaluation/01_live_demo.gif, 445 x 767).
# The SVG leaves this area empty; place the GIF here in Google Slides.
GIF_PANEL_W = 700
GIF_H = 708.0
GIF_W = GIF_H * 445 / 767
GIF_X = PANEL_X + (GIF_PANEL_W - GIF_W) / 2
GIF_Y = TOP + (BOTTOM - TOP - GIF_H) / 2


def build_01_live_demo() -> Path:
    c = SvgCanvas(
        title=LIVE_TITLE,
        aria_label=(
            f"{LIVE_TITLE}. Live See2Hear demo on a phone (animated GIF placed on the left) next to three facts: "
            "20+ FPS live detection, washroom, restaurant and gate signs, and fully on-device processing."
        ),
    )

    # Left: panel holding the phone GIF (added in Google Slides)
    c.mint_panel(PANEL_X, TOP, GIF_PANEL_W, BOTTOM - TOP, rx=28)

    x, w = 815, 730
    hero_h, row_h, gap = 290, 160, 32
    top = TOP + (BOTTOM - TOP - (hero_h + 2 * row_h + 2 * gap)) / 2

    # Hero metric: 20+ FPS (single centered text so the group stays balanced)
    c.dark_card(x, top, w, hero_h, accent=ORANGE, rx=22, bar_w=10)
    cx = x + 5 + w / 2
    c.add(
        f'<text x="{cx:.1f}" y="{top + 184:.1f}" font-family="Lato, Helvetica, Arial, sans-serif" '
        f'font-weight="700" text-anchor="middle" xml:space="preserve">'
        f'<tspan font-size="150" fill="{WHITE}">20+</tspan>'
        f'<tspan font-size="64" fill="{ORANGE}"> FPS</tspan></text>'
    )
    c.text(cx, top + 244, "Live detection", size=26, weight=400, color=MUTED_ON_DARK, anchor="middle")

    # Supported sign types (icon-only)
    y2 = top + hero_h + gap
    c.white_card(x, y2, w, row_h, stroke=TEAL, stroke_w=2.2, rx=22)
    for i, name in enumerate(["washroom", "restaurant", "gate"]):
        c.icon_badge(x + w * (i + 1) / 4, y2 + row_h / 2, 48, name, fill=TEAL)

    # On-device / offline (badge + label centered as a group)
    y3 = y2 + row_h + gap
    c.white_card(x, y3, w, row_h, stroke=TEAL, stroke_w=2.2, rx=22)
    c.icon_badge(cx - 112, y3 + row_h / 2, 48, "wifi_off", fill=ORANGE)
    c.text(cx - 38, y3 + row_h / 2 + 12, "On-device", size=34, weight=700, color=NAVY, anchor="start")

    return c.save(OUT_DIR / "01_live_demo.svg")


# ----------------------------------------------------------------------
# 02 — Feature checklist: See2Hear vs. current assistive apps
# ----------------------------------------------------------------------

PUGH_TITLE = "Comparing See2Hear with others"

# True = the app provides the feature (See2Hear has all of them).
# Evidence (checked Dec 2026):
#   Seeing AI — Short Text runs on-device; scene/AI descriptions need the cloud;
#     World channel spatial audio needs LiDAR and tracks objects, not signs; no spoken request or haptic guidance.
#   Lookout (Android) — Text mode works in airplane mode, other modes are not documented as offline;
#     Find mode gives direction + distance for a preset object list (not signs); Image Q&A by voice;
#     haptics only confirm actions.
#   Be My Eyes — volunteers over live video, Be My AI via OpenAI; both need internet.
#   Aira — trained human visual interpreters over live video (free at partner airports) who read
#     signs/displays and guide to gates; needs internet and a human on the call.
PUGH_APPS = ["See2Hear", "Seeing AI", "Lookout", "Be My Eyes", "Aira"]
PUGH_ROWS: list[tuple[str, str, list[bool]]] = [
    # icon, label, has-feature for [Seeing AI, Lookout, Be My Eyes, Aira]
    ("wifi_off", "Works offline", [False, False, False, False]),
    ("brain", "Autonomous", [True, True, False, False]),
    ("gate", "Finds airport signs", [False, False, True, True]),
    ("distance", "Distance & direction", [False, False, True, True]),
    ("vibrate", "Haptic guidance", [False, False, False, False]),
    ("mic", "Voice query", [False, True, True, True]),
    ("bolt", "Low latency", [True, True, False, False]),
    ("phone", "No extra hardware", [True, True, True, True]),
]


def build_02_pugh_chart() -> Path:
    c = SvgCanvas(
        title=PUGH_TITLE,
        aria_label=(
            f"{PUGH_TITLE}. Feature checklist: See2Hear checks all eight features (works offline, autonomous, "
            "finds airport signs, distance and direction, haptic guidance, voice query, low latency, no extra "
            "hardware); Seeing AI, Lookout, Be My Eyes and Aira each check only some."
        ),
    )
    c.mint_panel(PANEL_X, TOP, PANEL_W, BOTTOM - TOP, rx=28)

    label_x = 80
    col_x0, col_w, col_gap = 470, 200, 13
    col_cx = [col_x0 + i * (col_w + col_gap) + col_w / 2 for i in range(len(PUGH_APPS))]
    head_y, head_h = TOP + 22, 80
    row_y0 = head_y + head_h + 14
    row_h = (BOTTOM - 22 - row_y0) / len(PUGH_ROWS)

    # Zebra strips behind feature rows
    for i in range(len(PUGH_ROWS)):
        if i % 2 == 0:
            c.rect(72, row_y0 + i * row_h + 4, 1456, row_h - 8, fill=WHITE, rx=14)

    # Headers (same style for every app)
    for i, (name, cx) in enumerate(zip(PUGH_APPS, col_cx)):
        x = col_x0 + i * (col_w + col_gap)
        c.white_card(x, head_y, col_w, head_h, stroke=MINT_BORDER, stroke_w=2.0, rx=16)
        c.text(cx, head_y + head_h / 2 + 9, name, size=25, weight=700, color=NAVY, anchor="middle")

    # See2Hear column: orange outline only, so it stays part of the comparison
    pad = 6
    c.rect(col_x0 - pad, head_y - pad, col_w + 2 * pad, BOTTOM - 16 - head_y + 2 * pad,
           fill="none", stroke=ORANGE, stroke_w=3.2, rx=20)

    # Feature rows: check where the app has the feature, blank where it does not
    for r, (icon_name, label, has) in enumerate(PUGH_ROWS):
        cy = row_y0 + r * row_h + row_h / 2
        c.icon_badge(label_x + 28, cy, 22, icon_name, fill=TEAL, icon_scale=0.78)
        c.text(label_x + 64, cy + 8, label, size=24, weight=700, color=NAVY, anchor="start")
        c.icon_badge(col_cx[0], cy, 21, "check", fill=ORANGE, icon_scale=0.78)
        for cx, ok in zip(col_cx[1:], has):
            if ok:
                c.icon_badge(cx, cy, 21, "check", fill=TEAL, icon_scale=0.78)

    return c.save(OUT_DIR / "02_pugh_chart.svg")


# ----------------------------------------------------------------------
# 03 — Discussion: design trade-offs
# ----------------------------------------------------------------------

TRADEOFF_TITLE = "Design trade-offs: specialized and small, by choice"

# (chosen icon, chosen label, gave-up icon, gave-up label)
TRADEOFFS = [
    ("gate", "Airport signs", "search", "Any environment"),
    ("bolt", "Small, real-time models", "target", "Peak accuracy"),
    ("speaker", "Fixed templates", "chat", "Free-form replies"),
]


def build_03_discussion() -> Path:
    c = SvgCanvas(
        title=TRADEOFF_TITLE,
        aria_label=(
            f"{TRADEOFF_TITLE}. Three design trade-offs: airport-specific signs instead of any environment; "
            "small real-time on-device models instead of peak accuracy; fixed speech templates instead of "
            "free-form replies."
        ),
    )
    c.mint_panel(PANEL_X, TOP, PANEL_W, BOTTOM - TOP, rx=28)

    left_x, card_w = 120, 560
    right_x = 1600 - 120 - card_w
    mid_x = 800

    # Column headers
    head_y = TOP + 62
    c.pill(left_x + card_w / 2, head_y, 200, 46, "We chose", fill=ORANGE, stroke=None, text_color=WHITE, size=22)
    c.pill(right_x + card_w / 2, head_y, 200, 46, "We gave up", fill=DIM_FILL, stroke=DIM_BORDER,
           text_color=SLATE, size=22)

    row_h, gap = 168, 34
    y0 = head_y + 50
    for i, (ci, cl, gi, gl) in enumerate(TRADEOFFS):
        y = y0 + i * (row_h + gap)
        cy = y + row_h / 2

        # Chosen (dark card with orange accent)
        c.dark_card(left_x, y, card_w, row_h, accent=ORANGE, rx=22, bar_w=10)
        c.icon_badge(left_x + 92, cy, 44, ci, fill=ORANGE)
        c.text(left_x + 160, cy + 11, cl, size=31, weight=700, color=WHITE, anchor="start")

        # Trade arrow
        c.circle(mid_x, cy, 44, fill=WHITE, stroke=MINT_BORDER, stroke_w=2.0)
        c.line(mid_x - 30, cy, mid_x + 30, cy, stroke=TEAL, stroke_w=2.6,
               marker_start="arrow-teal", marker_end="arrow-teal")

        # Gave up (muted card)
        c.rect(right_x, y, card_w, row_h, fill=DIM_FILL, stroke=DIM_BORDER, stroke_w=2.0, rx=22)
        c.circle(right_x + 92, cy, 44, fill=WHITE, stroke=DIM_BORDER, stroke_w=2.0)
        c.icon(gi, right_x + 92, cy, color=DIM_TEXT, scale=44 / 26.0, stroke_w=2.6)
        c.text(right_x + 160, cy + 11, gl, size=31, weight=700, color=SLATE, anchor="start")

    return c.save(OUT_DIR / "03_discussion.svg")


# ----------------------------------------------------------------------
# 04 — Future directions
# ----------------------------------------------------------------------

FUTURE_TITLE = "Next steps: faster, broader, and tested with users"

# (icon, category, detail)
FUTURE = [
    ("bolt", "Speed", "More iPhones"),
    ("plane", "Scope", "Exits, baggage, security"),
    ("phone", "Devices", "Android, glasses, watch"),
    ("vibrate", "Integration", "Camera + haptics"),
    ("chat", "UX", "Blind user studies"),
]


def build_04_future() -> Path:
    c = SvgCanvas(
        title=FUTURE_TITLE,
        aria_label=(
            f"{FUTURE_TITLE}. Five directions: speed benchmarks on more iPhones; scope with exit, baggage and "
            "security signs; devices including Android, smart glasses and Apple Watch; camera and haptic "
            "integration testing; and user studies with blind and low-vision travellers."
        ),
    )
    c.mint_panel(PANEL_X, TOP, PANEL_W, BOTTOM - TOP, rx=28)

    n = len(FUTURE)
    gap = 26
    card_w = (PANEL_W - 2 * 40 - (n - 1) * gap) / n
    card_h = 560
    y = TOP + (BOTTOM - TOP - card_h) / 2

    for i, (icon_name, cat, detail) in enumerate(FUTURE):
        x = PANEL_X + 40 + i * (card_w + gap)
        cx = x + card_w / 2
        c.white_card(x, y, card_w, card_h, stroke=TEAL, stroke_w=2.2, rx=24)
        c.icon_badge(cx, y + 170, 70, icon_name, fill=NAVY, icon_color=ORANGE, icon_scale=1.85)
        c.text(cx, y + 318, cat, size=36, weight=700, color=NAVY, anchor="middle")
        c.line(cx - 40, y + 350, cx + 40, y + 350, stroke=ORANGE_BORDER, stroke_w=3.0)
        words = detail.split(", ")
        if len(words) == 1:
            c.text(cx, y + 418, detail, size=25, weight=400, color=SLATE, anchor="middle")
        else:
            c.multiline_text(cx, y + 430, [w + ("," if j < len(words) - 1 else "") for j, w in enumerate(words)],
                             size=25, weight=400, color=SLATE, anchor="middle", line_h=36)

    return c.save(OUT_DIR / "04_future_directions.svg")


# ----------------------------------------------------------------------
# 05 — Summary: proof points + Point. Feel. Hear.
# ----------------------------------------------------------------------

SUMMARY_TITLE = "See2Hear picks up where assistance stops"


def build_05_summary() -> Path:
    c = SvgCanvas(
        title=SUMMARY_TITLE,
        aria_label=(
            f"{SUMMARY_TITLE}. Three proof points: real-time at 20+ FPS, fully on-device, and no internet "
            "needed. Closing line: Point. Feel. Hear."
        ),
    )
    c.mint_panel(PANEL_X, TOP, PANEL_W, BOTTOM - TOP, rx=28)

    # Three proof points
    card_w, card_h, gap = 430, 300, 40
    x0 = 800 - (3 * card_w + 2 * gap) / 2
    y = TOP + 44
    proofs = [
        ("bolt", "20+ FPS", "Real-time"),
        ("phone", "On-device", "Vision + language"),
        ("wifi_off", "No internet", "Fully offline"),
    ]
    for i, (icon_name, hero, sub) in enumerate(proofs):
        x = x0 + i * (card_w + gap)
        cx = x + 5 + card_w / 2
        c.dark_card(x, y, card_w, card_h, accent=ORANGE, rx=22, bar_w=10)
        c.icon_badge(cx, y + 78, 40, icon_name, fill=ORANGE)
        c.text(cx, y + 192, hero, size=56, weight=700, color=WHITE, anchor="middle")
        c.text(cx, y + 246, sub, size=26, weight=400, color=MUTED_ON_DARK, anchor="middle")

    # Closing line: Point. Feel. Hear.
    band_y, band_h = y + card_h + 48, 290
    c.rect(x0, band_y, 3 * card_w + 2 * gap, band_h, fill=WHITE, stroke=ORANGE_BORDER, stroke_w=2.4, rx=26)
    c.rect(x0, band_y, 3 * card_w + 2 * gap, band_h, fill=ORANGE_SOFT, rx=26, opacity=0.55)
    steps = [("camera", "Point."), ("vibrate", "Feel."), ("speaker", "Hear.")]
    for i, (icon_name, word) in enumerate(steps):
        cx = x0 + i * (card_w + gap) + card_w / 2
        c.icon_badge(cx, band_y + 96, 52, icon_name, fill=TEAL if i < 2 else ORANGE)
        c.text(cx, band_y + 224, word, size=72, weight=700, color=NAVY, anchor="middle")
        if i < 2:
            ax = x0 + (i + 1) * (card_w + gap) - gap / 2
            c.line(ax - 34, band_y + 96, ax + 34, band_y + 96, stroke=TEAL, stroke_w=3.4, marker_end="arrow-teal")

    return c.save(OUT_DIR / "05_summary.svg")


# ----------------------------------------------------------------------
# 06 — Closing slide (full-bleed, no title header): wordmark + slogan
# ----------------------------------------------------------------------

CONCLUSION_TITLE = "See2Hear: Point. Feel. Hear."

# Full-bleed closing slide: exempt from the title-header check in build_final_presentation.
COVER_FILES = {"05_conclusion.svg"}


def build_05_conclusion() -> Path:
    c = SvgCanvas(aria_label=f"{CONCLUSION_TITLE} Large See2Hear wordmark with the slogan.")
    font = 'font-family="Lato, Helvetica, Arial, sans-serif"'

    # Wordmark, styled like the title slide (navy with an orange "2")
    c.add(
        f'<text x="800" y="430" {font} font-size="250" font-weight="900" letter-spacing="-6" '
        f'fill="{NAVY}" text-anchor="middle">See<tspan fill="{ORANGE}">2</tspan>Hear</text>'
    )
    c.rect(740, 490, 120, 9, fill=ORANGE, rx=4.5)

    # Slogan
    c.add(
        f'<text x="800" y="640" {font} font-size="76" font-weight="700" fill="{NAVY}" '
        f'text-anchor="middle" letter-spacing="1" xml:space="preserve">'
        f'Point<tspan fill="{ORANGE}">.</tspan>   Feel<tspan fill="{ORANGE}">.</tspan>   '
        f'Hear<tspan fill="{ORANGE}">.</tspan></text>'
    )

    return c.save(OUT_DIR / "05_conclusion.svg")


def build_all() -> list[Path]:
    return [
        build_01_live_demo(),
        build_02_pugh_chart(),
        build_03_discussion(),
        build_04_future(),
        build_05_summary(),
        build_05_conclusion(),
    ]


if __name__ == "__main__":
    for p in build_all():
        print("Built", p)
    print(f"GIF slot (1600x900): x={GIF_X:.1f} y={GIF_Y:.1f} w={GIF_W:.1f} h={GIF_H:.1f}; "
          f"Google Slides inches: x={GIF_X/160:.2f} y={GIF_Y/160:.2f} w={GIF_W/160:.2f} h={GIF_H/160:.2f}")
