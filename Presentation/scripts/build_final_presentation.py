"""Master reproducible builder for See2Hear final presentation SVGs & PNGs.

Generates all 25 presentation SVGs + 31 standalone vector icons across:
  - Presentation/svg/background/                 (title + 3 slides)
  - Presentation/svg/dataset/                    (3 slides — video sign dataset)
  - Presentation/svg/interactions/               (2 slides)
  - Presentation/svg/user_interaction/photo/     (4 slides — real airport frames)
  - Presentation/svg/user_interaction/vector/    (4 slides — pure vector art)
  - Presentation/svg/implementation/             (8 slides — zoom-in / zoom-out)
  - Presentation/svg/icons/                      (31 reusable standalone icons)

Validates XML well-formedness, 1600x900 viewBox, embedded Lato CSS, and enforces
the strict <= 20 words MAXIMUM per SVG on all managed sections.

Pass `--png` to mirror every slide SVG to `Presentation/png/<section>/<name>.png`
at 1600x900 via headless Google Chrome.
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
import build_implementation
import build_interactions
import build_user_interaction
from svg_kit import PNG_OUT, PRES_ROOT, SVG_OUT, export_standalone_icons

SVG_NS = "{http://www.w3.org/2000/svg}"
MAX_WORDS_MANAGED = 20
MANAGED_SECTIONS = {"dataset", "interactions", "user_interaction", "implementation"}
CHROME_BIN = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")


def count_words(text: str) -> int:
    """Count whitespace-separated tokens containing at least one alphanumeric character.

    Treats hyphenated/range/version tokens (e.g. 'Qwen2.5-1.5B', '5–15', '1–6', '>15m')
    as 1 word while ignoring standalone symbols like '·', '←', '↑', '→', '+', '—', '/'.
    """
    return sum(1 for tok in text.split() if re.search(r"[A-Za-z0-9]", tok))


def validate_svg(path: Path) -> int:
    raw = path.read_text(encoding="utf-8")
    root = ET.fromstring(raw)
    viewbox = root.attrib.get("viewBox")
    if viewbox != "0 0 1600 900":
        raise ValueError(f"{path}: unexpected viewBox {viewbox!r}")
    if "@font-face" not in raw or "Lato" not in raw:
        raise ValueError(f"{path}: missing embedded Lato @font-face")
    words = 0
    for elem in root.iter(f"{SVG_NS}text"):
        txt = "".join(elem.itertext()).strip()
        if txt:
            words += count_words(txt)
    return words


def export_pngs(svg_paths: list[Path]) -> list[Path]:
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
    parser = argparse.ArgumentParser(description="Build See2Hear final presentation SVGs (and optional PNGs).")
    parser.add_argument("--png", action="store_true", help="Render all slide SVGs to Presentation/png/ at 1600x900.")
    args = parser.parse_args()

    icon_paths = export_standalone_icons()

    paths: list[Path] = []
    paths.extend(build_background.build_all())
    paths.extend(build_dataset.build_all())
    paths.extend(build_interactions.build_all())
    paths.extend(build_user_interaction.build_all())
    paths.extend(build_implementation.build_all())

    print(f"Exported {len(icon_paths)} standalone icons to Presentation/svg/icons/")
    print(f"Generated {len(paths)} presentation SVGs:\n")

    violations: list[tuple[Path, int]] = []
    for path in paths:
        words = validate_svg(path)
        rel = path.relative_to(PRES_ROOT)
        section = path.relative_to(SVG_OUT).parts[0]
        kb = path.stat().st_size / 1024.0
        flag = ""
        if section in MANAGED_SECTIONS and words > MAX_WORDS_MANAGED:
            violations.append((rel, words))
            flag = "  [EXCEEDS 20-WORD LIMIT]"
        print(f"  {str(rel):<52}  {words:>3} words  ({kb:>6.1f} KB){flag}")

    if violations:
        print("\nERROR: The following managed SVGs exceed the 20-word maximum:", file=sys.stderr)
        for rel, w in violations:
            print(f"  - {rel}: {w} words", file=sys.stderr)
        sys.exit(1)

    if args.png:
        print(f"\nRendering {len(paths)} PNGs to Presentation/png/ (1600x900)...")
        png_paths = export_pngs(paths)
        print(f"Rendered {len(png_paths)} PNGs successfully.")


if __name__ == "__main__":
    main()
