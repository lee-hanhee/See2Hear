"""Master reproducible builder for See2Hear final presentation SVGs & high-res PNGs.

Generates all 25 presentation SVGs + 31 standalone vector icons across:
  - Presentation/svg/background/                 (title + 3 slides)
  - Presentation/svg/dataset/                    (3 slides — video sign dataset)
  - Presentation/svg/interactions/               (2 slides)
  - Presentation/svg/user_interaction/photo/     (4 slides — real airport frames)
  - Presentation/svg/user_interaction/vector/    (4 slides — pure vector art)
  - Presentation/svg/implementation/             (8 slides — zoom-in / zoom-out)
  - Presentation/svg/evaluation/                 (evaluation & discussion; GIFs in Presentation/gif/)
  - Presentation/svg/icons/                      (31 reusable standalone icons)

Validates XML well-formedness, 1600x900 viewBox, embedded Lato CSS, embedded
slide titles (on all content slides), and enforces the strict <= 20 words MAXIMUM
on the figure body (excluding `<g data-role="slide-title">`) for managed sections.

Pass `--png` to mirror every slide SVG to `Presentation/png/<section>/<name>.png`
at 2x high resolution (`3200x1800`, configurable via `--scale`) via headless Chrome.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import build_background
import build_dataset
import build_dividers
import build_evaluation
import build_implementation
import build_interactions
import build_user_interaction
from svg_kit import PNG_OUT, PRES_ROOT, SVG_OUT, export_standalone_icons

SVG_NS = "{http://www.w3.org/2000/svg}"
MAX_WORDS_MANAGED = 20
MANAGED_SECTIONS = {"dataset", "interactions", "user_interaction", "implementation", "evaluation"}
COVER_SLIDES = {"00_title.svg"} | build_dividers.DIVIDER_FILES | build_evaluation.COVER_FILES  # full-bleed slides without a title header
# Per-slide word-limit exceptions (approved): the app comparison needs app names and feature labels.
WORD_LIMIT_OVERRIDES = {"evaluation/02_pugh_chart.svg": 40}
CHROME_BIN = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def count_words(text: str) -> int:
    """Count whitespace-separated tokens containing at least one alphanumeric character.

    Treats hyphenated/range/version tokens (e.g. 'Qwen2.5-1.5B', '5–15', '1–6', '>15m')
    as 1 word while ignoring standalone symbols like '·', '←', '↑', '→', '+', '—', '/'.
    """
    return sum(1 for tok in text.split() if re.search(r"[A-Za-z0-9]", tok))


def validate_svg(path: Path) -> tuple[int, str]:
    """Return (body_word_count, embedded_title_text).

    Text inside `<g data-role="slide-title">` is excluded from body_word_count so
    the <= 20 words figure-body cap stays strictly focused on the diagram itself.
    """
    raw = path.read_text(encoding="utf-8")
    root = ET.fromstring(raw)
    viewbox = root.attrib.get("viewBox")
    if viewbox != "0 0 1600 900":
        raise ValueError(f"{path}: unexpected viewBox {viewbox!r}")
    if "@font-face" not in raw or "Lato" not in raw:
        raise ValueError(f"{path}: missing embedded Lato @font-face")

    title_texts: list[str] = []
    body_words = 0

    def walk(node: ET.Element, in_title: bool) -> None:
        nonlocal body_words
        now_title = in_title or node.attrib.get("data-role") == "slide-title"
        if node.tag == f"{SVG_NS}text":
            txt = "".join(node.itertext()).strip()
            if txt:
                if now_title:
                    title_texts.append(txt)
                else:
                    body_words += count_words(txt)
            return
        for child in node:
            walk(child, now_title)

    walk(root, False)
    return body_words, " ".join(title_texts).strip()


def export_pngs(svg_paths: list[Path], scale: float = 2.0) -> list[Path]:
    if not CHROME_BIN.exists():
        raise FileNotFoundError(f"Google Chrome not found at {CHROME_BIN}")
    png_paths: list[Path] = []
    for svg_path in svg_paths:
        rel = svg_path.relative_to(SVG_OUT)
        png_path = (PNG_OUT / rel).with_suffix(".png")
        png_path.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            str(CHROME_BIN),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--window-size=1600,900",
            f"--force-device-scale-factor={scale:g}",
            f"--screenshot={png_path}",
            svg_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0 or not png_path.exists():
            raise RuntimeError(
                f"Failed to render {svg_path.name} -> {png_path}: "
                f"rc={res.returncode}\n{res.stderr.strip()}"
            )
        png_paths.append(png_path)
    return png_paths


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build See2Hear final presentation SVGs (and optional high-res PNGs)."
    )
    parser.add_argument(
        "--png",
        action="store_true",
        help="Render all slide SVGs to Presentation/png/ at high resolution.",
    )
    parser.add_argument(
        "--scale",
        type=float,
        default=2.0,
        help="Device scale factor for --png export (default: 2.0 -> 3200x1800).",
    )
    args = parser.parse_args()

    icon_paths = export_standalone_icons()

    paths: list[Path] = []
    paths.extend(build_background.build_all())
    paths.extend(build_dataset.build_all())
    paths.extend(build_interactions.build_all())
    paths.extend(build_user_interaction.build_all())
    paths.extend(build_implementation.build_all())
    paths.extend(build_evaluation.build_all())
    paths.extend(build_dividers.build_all())

    print(f"Exported {len(icon_paths)} standalone icons to Presentation/svg/icons/")
    print(f"Generated {len(paths)} presentation SVGs:\n")

    violations: list[tuple[Path, str]] = []
    for path in paths:
        body_words, embedded_title = validate_svg(path)
        rel = path.relative_to(PRES_ROOT)
        section = path.relative_to(SVG_OUT).parts[0]
        kb = path.stat().st_size / 1024.0
        flags: list[str] = []
        limit = WORD_LIMIT_OVERRIDES.get(path.relative_to(SVG_OUT).as_posix(), MAX_WORDS_MANAGED)
        if section in MANAGED_SECTIONS and body_words > limit:
            violations.append((rel, f"{body_words} body words (> {limit})"))
            flags.append(f"[EXCEEDS {limit}-WORD BODY LIMIT]")
        if path.name not in COVER_SLIDES and not embedded_title:
            violations.append((rel, "missing embedded slide title"))
            flags.append("[MISSING TITLE]")
        flag_str = f"  {' '.join(flags)}" if flags else ""
        title_tag = "titled" if embedded_title else "cover "
        print(f"  {str(rel):<52}  {body_words:>3} body w | {title_tag} ({kb:>6.1f} KB){flag_str}")

    if violations:
        print("\nERROR: Presentation validation failed:", file=sys.stderr)
        for rel, reason in violations:
            print(f"  - {rel}: {reason}", file=sys.stderr)
        sys.exit(1)

    if args.png:
        out_w = int(round(1600 * args.scale))
        out_h = int(round(900 * args.scale))
        print(f"\nRendering {len(paths)} PNGs to Presentation/png/ ({out_w}x{out_h}, {args.scale:g}x)...")
        png_paths = export_pngs(paths, scale=args.scale)
        print(f"Rendered {len(png_paths)} PNGs successfully.")


if __name__ == "__main__":
    main()
