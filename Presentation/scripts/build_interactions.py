"""Generate Section 1 (Subsystem Interactions) presentation SVGs — v3 balanced."""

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
        aria_label=(
            "See2Hear system architecture: Voice and Camera feed Language, Vision, "
            "and Orchestration on-device. Orchestration tracks the active request, routes "
            "frames to Vision, and triggers speech and haptics."
        )
    )

    c.mint_panel(50, 52, 1500, 720, rx=28)

    # Left input cards (Voice & Camera)
    c.white_card(92, 160, 148, 144, stroke=TEAL, stroke_w=2.2, rx=18)
    c.icon("mic", 166, 212, color=TEAL, scale=1.35, stroke_w=2.8)
    c.text(166, 272, "Voice", size=23, weight=700, color=NAVY, anchor="middle")

    c.white_card(92, 548, 148, 144, stroke=TEAL, stroke_w=2.2, rx=18)
    c.icon("camera", 166, 600, color=TEAL, scale=1.35, stroke_w=2.8)
    c.text(166, 660, "Camera", size=23, weight=700, color=NAVY, anchor="middle")

    # Middle-left subsystem cards
    # Language (Input)
    c.rect(314, 140, 290, 184, fill=NAVY, rx=18)
    c.add(f'<path d="M323 140 A9 9 0 0 0 314 149 V315 A9 9 0 0 0 323 324 Z" fill="{ORANGE}"/>')
    c.icon_badge(463, 196, 28, "mic", fill=ORANGE)
    c.text(463, 256, "Language", size=27, weight=700, color=WHITE, anchor="middle")
    c.text(463, 290, "STT + Qwen2.5", size=19, weight=400, color=MUTED_ON_DARK, anchor="middle")

    # Vision
    c.rect(314, 358, 290, 184, fill=NAVY, rx=18)
    c.add(f'<path d="M323 358 A9 9 0 0 0 314 367 V533 A9 9 0 0 0 323 542 Z" fill="{ORANGE}"/>')
    c.icon_badge(463, 414, 28, "eye", fill=ORANGE)
    c.text(463, 474, "Vision", size=27, weight=700, color=WHITE, anchor="middle")
    c.text(463, 508, "9 Core ML models", size=19, weight=400, color=MUTED_ON_DARK, anchor="middle")

    # Central Orchestration hub with 3 concise active-verb rows
    ox, oy, ow, oh = 766, 114, 292, 598
    c.rect(ox, oy, ow, oh, fill=NAVY, rx=20)
    c.add(
        f'<path d="M{ox + 10:.1f} {oy:.1f} A10 10 0 0 0 {ox:.1f} {oy + 10:.1f} '
        f'V{oy + oh - 10:.1f} A10 10 0 0 0 {ox + 10:.1f} {oy + oh:.1f} Z" fill="{ORANGE}"/>'
    )
    ocx = ox + ow / 2 + 4
    c.icon_badge(ocx, oy + 92, 38, "hub", fill=ORANGE, icon_scale=1.35)
    c.text(ocx, oy + 172, "Orchestration", size=30, weight=700, color=WHITE, anchor="middle")
    c.text(ocx, oy + 206, "Central controller", size=18.5, weight=400, color=MUTED_ON_DARK, anchor="middle")

    actions = [
        ("Tracks", "active request"),
        ("Routes frames", "to Vision"),
        ("Triggers speech", "& haptics"),
    ]
    start_y = oy + 264
    step_y = 112
    for idx, (l1, l2) in enumerate(actions):
        ry = start_y + idx * step_y
        c.line(ox + 34, ry - 20, ox + ow - 28, ry - 20, stroke=DIVIDER, stroke_w=1.6)
        c.text(ocx, ry + 20, l1, size=21.5, weight=700, color=WHITE, anchor="middle")
        c.text(ocx, ry + 50, l2, size=20, weight=400, color=MUTED_ON_DARK, anchor="middle")

    # Right output cards (Language TTS + Haptic)
    c.rect(1214, 170, 290, 184, fill=NAVY, rx=18)
    c.add(f'<path d="M1223 170 A9 9 0 0 0 1214 179 V345 A9 9 0 0 0 1223 354 Z" fill="{ORANGE}"/>')
    c.icon_badge(1363, 226, 28, "speaker", fill=ORANGE)
    c.text(1363, 286, "Language", size=27, weight=700, color=WHITE, anchor="middle")
    c.text(1363, 320, "On-device TTS", size=19, weight=400, color=MUTED_ON_DARK, anchor="middle")

    c.rect(1214, 474, 290, 184, fill=NAVY, rx=18)
    c.add(f'<path d="M1223 474 A9 9 0 0 0 1214 483 V649 A9 9 0 0 0 1223 658 Z" fill="{ORANGE}"/>')
    c.icon_badge(1363, 530, 28, "vibrate", fill=ORANGE)
    c.text(1363, 590, "Haptic", size=27, weight=700, color=WHITE, anchor="middle")
    c.text(1363, 624, "Off · Low · High", size=19, weight=400, color=MUTED_ON_DARK, anchor="middle")

    # Clear descriptive arrow labels restored
    c.polyline_arrow([(240, 232), (310, 232)], color=NAVY, stroke_w=3.0)
    c.polyline_arrow([(604, 232), (762, 232)], color=NAVY, stroke_w=3.0)
    c.text(683, 214, "Request", size=19.5, weight=700, color=TEAL, anchor="middle")

    c.polyline_arrow([(766, 414), (608, 414)], color=NAVY, stroke_w=3.0)
    c.text(687, 396, "Frame + target", size=18.5, weight=700, color=TEAL, anchor="middle")

    c.polyline_arrow([(604, 488), (762, 488)], color=NAVY, stroke_w=3.0)
    c.text(683, 470, "Sign info", size=19.5, weight=700, color=TEAL, anchor="middle")

    c.polyline_arrow([(240, 620), (762, 620)], color=NAVY, stroke_w=3.0)
    c.text(496, 602, "Live camera frames", size=19.5, weight=700, color=TEAL, anchor="middle")

    c.polyline_arrow([(1058, 262), (1210, 262)], color=NAVY, stroke_w=3.0)
    c.text(1134, 244, "Speech", size=19.5, weight=700, color=TEAL, anchor="middle")

    c.polyline_arrow([(1058, 566), (1210, 566)], color=NAVY, stroke_w=3.0)
    c.text(1134, 548, "Vibration", size=19.5, weight=700, color=TEAL, anchor="middle")

    # Bottom offline pill
    c.pill(800, 830, 420, 48, "100% On-Device  ·  Offline", fill=TEAL_SOFT, stroke=TEAL, text_color=NAVY, size=20)

    return c.save(OUT_DIR / "01_system_architecture.svg")


def build_02_fast_slow_loop() -> Path:
    c = SvgCanvas(
        aria_label=(
            "Orchestration separates a fast YOLO11n search loop running every frame from a slow "
            "parallel verification pass with a two-second high haptic pulse and five-frame majority vote."
        )
    )

    # ------------------------------------------------------------------
    # Top Band: FAST · EVERY FRAME
    # ------------------------------------------------------------------
    c.mint_panel(60, 50, 1480, 308, rx=28)
    c.pill(224, 96, 276, 40, "FAST  ·  EVERY FRAME", fill=TEAL, stroke=None, text_color=WHITE, size=16)

    # 1. Camera
    c.white_card(122, 140, 300, 138, stroke=TEAL, stroke_w=2.4, rx=18)
    c.icon_badge(184, 209, 28, "camera", fill=TEAL)
    c.text(230, 200, "Camera", size=24, weight=700, color=NAVY, anchor="start")
    c.text(230, 230, "Latest frame", size=18, weight=400, color=SLATE, anchor="start")

    c.polyline_arrow([(422, 209), (602, 209)], color=TEAL, stroke_w=3.4)

    # 2. YOLO11n Detector
    c.dark_card(
        606,
        134,
        388,
        150,
        title="YOLO11n",
        subtitle="Fast sign detector",
        accent=TEAL,
        title_size=29,
        sub_size=19,
    )

    c.polyline_arrow([(994, 209), (1152, 209)], color=TEAL, stroke_w=3.4)

    # 3. Low Haptic
    c.white_card(1156, 140, 322, 138, stroke=TEAL, stroke_w=2.4, rx=18)
    c.icon_badge(1218, 209, 28, "vibrate", fill=TEAL)
    c.text(1264, 200, "Low Haptic", size=24, weight=700, color=NAVY, anchor="start")
    c.text(1264, 230, "Off or low buzz", size=18, weight=400, color=SLATE, anchor="start")

    # Clean dashed sweep loop underneath
    c.polyline_arrow(
        [(1317, 278), (1317, 328), (272, 328), (272, 282)],
        color=TEAL,
        stroke_w=2.8,
        dash="9 6",
        radius=16,
    )

    # ------------------------------------------------------------------
    # Middle Bridge: CENTER LOCK (centered at x=800)
    # ------------------------------------------------------------------
    c.polyline_arrow([(800, 358), (800, 404)], color=ORANGE, stroke_w=4.0)
    c.rect(584, 408, 432, 68, fill=NAVY, stroke=ORANGE, stroke_w=3.2, rx=34)
    c.icon_badge(628, 442, 23, "target", fill=ORANGE, icon_scale=0.82)
    c.text(816, 451, "Center Lock  ·  3 frames", size=24, weight=700, color=WHITE, anchor="middle")
    c.polyline_arrow([(800, 476), (800, 518)], color=ORANGE, stroke_w=4.0)

    # ------------------------------------------------------------------
    # Bottom Band: SLOW · ONCE STEADY (restored informative Read & vote card!)
    # ------------------------------------------------------------------
    c.rect(60, 522, 1480, 330, fill=ORANGE_SOFT, stroke=ORANGE_BORDER, stroke_w=2.0, rx=28)
    c.pill(224, 568, 276, 40, "SLOW  ·  ONCE STEADY", fill=ORANGE, stroke=None, text_color=WHITE, size=16)

    # Parallel fork badge
    c.pill(194, 704, 156, 52, "Parallel", fill=WHITE, stroke=ORANGE, text_color=ORANGE, size=20)

    # Upper branch: High Haptic · 2s (Hold still)
    c.polyline_arrow([(272, 704), (344, 704), (344, 638), (416, 638)], color=ORANGE, stroke_w=3.4, radius=14)
    c.white_card(420, 586, 496, 104, stroke=ORANGE, stroke_w=2.6, rx=18)
    c.icon_badge(480, 638, 28, "vibrate", fill=ORANGE)
    c.text(530, 630, "High Haptic  ·  2s", size=24, weight=700, color=NAVY, anchor="start")
    c.text(530, 662, "Hold steady for reading", size=18.5, weight=700, color=ORANGE, anchor="start")

    # Lower branch: Read & vote across 5 frames (restored informative phrasing!)
    c.polyline_arrow([(272, 704), (344, 704), (344, 768), (416, 768)], color=ORANGE, stroke_w=3.4, radius=14)
    c.dark_card(
        420,
        710,
        496,
        118,
        eyebrow="VISION · SLOW TRACK",
        title="Read & vote across 5 frames",
        subtitle="Sign details + distance  ·  ≥ 3 agree",
        accent=ORANGE,
        title_size=23,
        sub_size=17.5,
    )

    # Converge both branches into Speak Result
    c.polyline_arrow([(916, 638), (1012, 638), (1012, 704), (1098, 704)], color=ORANGE, stroke_w=3.4, radius=14)
    c.polyline_arrow([(916, 768), (1012, 768), (1012, 704), (1098, 704)], color=ORANGE, stroke_w=3.4, radius=14)

    # Right hero output: Speak Result
    c.dark_card(
        1102,
        616,
        380,
        176,
        eyebrow="LANGUAGE · OUTPUT",
        title="Speak verified result",
        subtitle="Haptics off · Distance & arrow",
        accent=ORANGE,
        title_size=26,
        sub_size=18,
        highlight_ring=ORANGE,
    )
    c.icon_badge(1292, 616, 28, "speaker", fill=ORANGE)

    return c.save(OUT_DIR / "02_fast_slow_loop.svg")


def build_all() -> list[Path]:
    return [
        build_01_system_architecture(),
        build_02_fast_slow_loop(),
    ]


if __name__ == "__main__":
    for p in build_all():
        print("Built", p)
