"""Generate Section 1 (Subsystem Interactions) presentation SVGs — icon-first, <= 20 words."""

from __future__ import annotations

from pathlib import Path

from svg_kit import (
    DIVIDER,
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

OUT_DIR = SVG_OUT / "interactions"


def build_01_system_architecture() -> Path:
    c = SvgCanvas(
        title="Four on-device subsystems coordinate speech, vision, and haptics",
        fit_below_title=True,
        aria_label=(
            "See2Hear system architecture: Voice and Camera feed Language (Parser and Qwen2.5-1.5B), "
            "Vision (9 Core ML models), and central Orchestration on-device, which triggers TTS and "
            "Off/Guide/High haptics completely offline."
        ),
    )

    c.mint_panel(50, 52, 1500, 720, rx=28)

    # Left input cards: icon-only (universal mic & camera icons)
    c.white_card(96, 166, 136, 136, stroke=TEAL, stroke_w=2.4, rx=20)
    c.icon("mic", 164, 234, color=TEAL, scale=1.65, stroke_w=2.8)

    c.white_card(96, 548, 136, 136, stroke=TEAL, stroke_w=2.4, rx=20)
    c.icon("camera", 164, 616, color=TEAL, scale=1.65, stroke_w=2.8)

    # Middle-left subsystem cards
    # Language (Input): Parser + Qwen2.5-1.5B
    c.rect(314, 140, 296, 188, fill=NAVY, rx=18)
    c.add(f'<path d="M323 140 A9 9 0 0 0 314 149 V319 A9 9 0 0 0 323 328 Z" fill="{ORANGE}"/>')
    c.icon_badge(466, 196, 28, "mic", fill=ORANGE)
    c.text(466, 258, "Language", size=27, weight=700, color=WHITE, anchor="middle")
    c.text(466, 294, "Parser + Qwen2.5-1.5B", size=18.5, weight=400, color=MUTED_ON_DARK, anchor="middle")

    # Vision: 9 Core ML
    c.rect(314, 358, 296, 188, fill=NAVY, rx=18)
    c.add(f'<path d="M323 358 A9 9 0 0 0 314 367 V537 A9 9 0 0 0 323 546 Z" fill="{ORANGE}"/>')
    c.icon_badge(466, 414, 28, "eye", fill=ORANGE)
    c.text(466, 476, "Vision", size=27, weight=700, color=WHITE, anchor="middle")
    c.text(466, 512, "9 Core ML", size=19.5, weight=400, color=MUTED_ON_DARK, anchor="middle")

    # Central Orchestration hub with icon-only action strips
    ox, oy, ow, oh = 766, 114, 292, 598
    c.rect(ox, oy, ow, oh, fill=NAVY, rx=20)
    c.add(
        f'<path d="M{ox + 10:.1f} {oy:.1f} A10 10 0 0 0 {ox:.1f} {oy + 10:.1f} '
        f'V{oy + oh - 10:.1f} A10 10 0 0 0 {ox + 10:.1f} {oy + oh:.1f} Z" fill="{ORANGE}"/>'
    )
    ocx = ox + ow / 2 + 4
    c.icon_badge(ocx, oy + 96, 40, "hub", fill=ORANGE, icon_scale=1.4)
    c.text(ocx, oy + 182, "Orchestration", size=30, weight=700, color=WHITE, anchor="middle")

    # 3 crisp visual icon rows inside Orchestration (Track -> Route -> Trigger)
    row_specs = [
        (["target"], TEAL, oy + 266),
        (["camera", "eye"], TEAL, oy + 382),
        (["speaker", "vibrate"], ORANGE, oy + 498),
    ]
    for icons, accent_col, ry in row_specs:
        c.line(ox + 36, ry - 44, ox + ow - 28, ry - 44, stroke=DIVIDER, stroke_w=1.6)
        if len(icons) == 1:
            c.circle(ocx, ry + 10, 30, fill="#2A3A59", stroke=accent_col, stroke_w=2.2)
            c.icon(icons[0], ocx, ry + 10, color=WHITE, scale=1.1, stroke_w=2.6)
        else:
            c.circle(ocx - 46, ry + 10, 28, fill="#2A3A59", stroke=accent_col, stroke_w=2.2)
            c.icon(icons[0], ocx - 46, ry + 10, color=WHITE, scale=1.0, stroke_w=2.6)
            c.polyline_arrow([(ocx - 14, ry + 10), (ocx + 12, ry + 10)], color=accent_col, stroke_w=2.6)
            c.circle(ocx + 46, ry + 10, 28, fill="#2A3A59", stroke=accent_col, stroke_w=2.2)
            c.icon(icons[1], ocx + 46, ry + 10, color=WHITE, scale=1.0, stroke_w=2.6)

    # Right output cards (TTS + Haptic)
    c.rect(1214, 170, 290, 184, fill=NAVY, rx=18)
    c.add(f'<path d="M1223 170 A9 9 0 0 0 1214 179 V345 A9 9 0 0 0 1223 354 Z" fill="{ORANGE}"/>')
    c.icon_badge(1363, 228, 30, "speaker", fill=ORANGE)
    c.text(1363, 296, "TTS", size=30, weight=700, color=WHITE, anchor="middle")

    c.rect(1214, 474, 290, 184, fill=NAVY, rx=18)
    c.add(f'<path d="M1223 474 A9 9 0 0 0 1214 483 V649 A9 9 0 0 0 1223 658 Z" fill="{ORANGE}"/>')
    c.icon_badge(1363, 530, 30, "vibrate", fill=ORANGE)
    c.text(1363, 592, "Haptic", size=27, weight=700, color=WHITE, anchor="middle")
    c.text(1363, 626, "Off · Guide · High", size=19, weight=400, color=MUTED_ON_DARK, anchor="middle")

    # Clean directional arrows (no cluttered text labels)
    c.polyline_arrow([(232, 234), (310, 234)], color=NAVY, stroke_w=3.2)
    c.polyline_arrow([(610, 234), (762, 234)], color=NAVY, stroke_w=3.2)
    c.polyline_arrow([(766, 414), (614, 414)], color=NAVY, stroke_w=3.2)
    c.polyline_arrow([(610, 488), (762, 488)], color=NAVY, stroke_w=3.2)
    c.polyline_arrow([(232, 616), (762, 616)], color=NAVY, stroke_w=3.2)
    c.polyline_arrow([(1058, 262), (1210, 262)], color=NAVY, stroke_w=3.2)
    c.polyline_arrow([(1058, 566), (1210, 566)], color=NAVY, stroke_w=3.2)

    # Bottom offline badge with wifi_off icon
    c.rect(682, 804, 236, 52, fill=TEAL_SOFT, stroke=TEAL, stroke_w=2.2, rx=26)
    c.icon("wifi_off", 734, 830, color=TEAL, scale=1.05, stroke_w=2.6)
    c.text(814, 837, "Offline", size=22, weight=700, color=NAVY, anchor="middle")

    return c.save(OUT_DIR / "01_system_architecture.svg")


def build_02_fast_slow_loop() -> Path:
    c = SvgCanvas(
        title="Orchestration decouples fast detection from slow sign verification",
        fit_below_title=True,
        aria_label=(
            "Orchestration separates a fast YOLO11n search loop with Guiding haptics from a slow "
            "parallel pass triggered after 2 sightings: a 2-second High haptic pulse and 2/2 agreement read."
        ),
    )

    # ------------------------------------------------------------------
    # Top Band: FAST
    # ------------------------------------------------------------------
    c.mint_panel(60, 50, 1480, 308, rx=28)
    c.pill(160, 96, 136, 40, "FAST", fill=TEAL, stroke=None, text_color=WHITE, size=17)

    # 1. Camera (icon-only)
    c.white_card(162, 144, 190, 132, stroke=TEAL, stroke_w=2.4, rx=20)
    c.icon_badge(257, 210, 34, "camera", fill=TEAL, icon_scale=1.2)

    c.polyline_arrow([(352, 210), (586, 210)], color=TEAL, stroke_w=3.6)

    # 2. YOLO11n Detector
    c.rect(590, 136, 420, 148, fill=NAVY, rx=20)
    c.add(f'<path d="M600 136 A10 10 0 0 0 590 146 V274 A10 10 0 0 0 600 284 Z" fill="{TEAL}"/>')
    c.icon_badge(672, 210, 30, "eye", fill=TEAL, icon_scale=1.1)
    c.text(838, 221, "YOLO11n", size=34, weight=700, color=WHITE, anchor="middle")

    c.polyline_arrow([(1010, 210), (1186, 210)], color=TEAL, stroke_w=3.6)

    # 3. Guiding Haptic
    c.white_card(1190, 144, 286, 132, stroke=TEAL, stroke_w=2.4, rx=20)
    c.icon_badge(1254, 210, 30, "vibrate", fill=TEAL, icon_scale=1.1)
    c.text(1306, 219, "Guiding", size=27, weight=700, color=NAVY, anchor="start")

    # Clean dashed sweep loop underneath
    c.polyline_arrow(
        [(1333, 276), (1333, 328), (257, 328), (257, 280)],
        color=TEAL,
        stroke_w=2.8,
        dash="9 6",
        radius=16,
    )

    # ------------------------------------------------------------------
    # Middle Bridge: 2 Sightings (synced to SightingStreak.length = 2)
    # ------------------------------------------------------------------
    c.polyline_arrow([(800, 358), (800, 404)], color=ORANGE, stroke_w=4.0)
    c.rect(632, 408, 336, 68, fill=NAVY, stroke=ORANGE, stroke_w=3.2, rx=34)
    c.icon_badge(678, 442, 23, "target", fill=ORANGE, icon_scale=0.85)
    c.text(822, 451, "2 Sightings", size=26, weight=700, color=WHITE, anchor="middle")
    c.polyline_arrow([(800, 476), (800, 518)], color=ORANGE, stroke_w=4.0)

    # ------------------------------------------------------------------
    # Bottom Band: SLOW
    # ------------------------------------------------------------------
    c.rect(60, 522, 1480, 330, fill=ORANGE_SOFT, stroke=ORANGE_BORDER, stroke_w=2.0, rx=28)
    c.pill(160, 568, 136, 40, "SLOW", fill=ORANGE, stroke=None, text_color=WHITE, size=17)

    # Parallel icon badge (wordless)
    c.circle(210, 704, 34, fill=WHITE, stroke=ORANGE, stroke_w=2.8)
    c.icon("parallel", 210, 704, color=ORANGE, scale=1.25, stroke_w=2.8)

    # Upper branch: High · 2s
    c.polyline_arrow([(244, 704), (344, 704), (344, 636), (426, 636)], color=ORANGE, stroke_w=3.4, radius=14)
    c.white_card(430, 582, 470, 108, stroke=ORANGE, stroke_w=2.6, rx=20)
    c.icon_badge(496, 636, 30, "vibrate", fill=ORANGE, icon_scale=1.08)
    c.text(552, 646, "High · 2s", size=28, weight=700, color=NAVY, anchor="start")
    c.icon("lock", 846, 636, color=ORANGE, scale=1.15, stroke_w=2.6)

    # Lower branch: 2 / 2 Agree (with distance + arrow icons)
    c.polyline_arrow([(244, 704), (344, 704), (344, 770), (426, 770)], color=ORANGE, stroke_w=3.4, radius=14)
    c.rect(430, 714, 470, 112, fill=NAVY, rx=20)
    c.add(f'<path d="M440 714 A10 10 0 0 0 430 724 V816 A10 10 0 0 0 440 826 Z" fill="{ORANGE}"/>')
    c.icon_badge(496, 770, 28, "check", fill=ORANGE, icon_scale=1.0)
    c.text(552, 780, "2 / 2 Agree", size=28, weight=700, color=WHITE, anchor="start")
    c.icon("distance", 796, 770, color=MUTED_ON_DARK, scale=1.05, stroke_w=2.4)
    c.icon("arrow_left", 848, 770, color=MUTED_ON_DARK, scale=1.05, stroke_w=2.6)

    # Converge both branches into Speak
    c.polyline_arrow([(900, 636), (1012, 636), (1012, 704), (1126, 704)], color=ORANGE, stroke_w=3.4, radius=14)
    c.polyline_arrow([(900, 770), (1012, 770), (1012, 704), (1126, 704)], color=ORANGE, stroke_w=3.4, radius=14)

    # Right hero output: Speak
    c.dark_card(
        1130,
        620,
        340,
        168,
        title="Speak",
        accent=ORANGE,
        title_size=36,
        highlight_ring=ORANGE,
    )
    c.icon_badge(1300, 620, 32, "speaker", fill=ORANGE, icon_scale=1.15)

    return c.save(OUT_DIR / "02_fast_slow_loop.svg")


def build_all() -> list[Path]:
    return [
        build_01_system_architecture(),
        build_02_fast_slow_loop(),
    ]


if __name__ == "__main__":
    for p in build_all():
        print("Built", p)
