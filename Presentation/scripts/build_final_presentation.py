"""Master reproducible builder for See2Hear final presentation SVGs.

Generates all 22 SVGs across:
  - Presentation/svg/background/                 (title + 3 slides)
  - Presentation/svg/interactions/               (2 slides)
  - Presentation/svg/user_interaction/photo/     (4 slides — real airport frames)
  - Presentation/svg/user_interaction/vector/    (4 slides — pure vector art)
  - Presentation/svg/implementation/             (8 slides — zoom-in / zoom-out)

Validates XML well-formedness, 1600x900 viewBox, embedded Lato CSS, and
reports text word count per slide to maintain Pecha Kucha readability.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

import build_background
import build_implementation
import build_interactions
import build_user_interaction
from svg_kit import PRES_ROOT

SVG_NS = "{http://www.w3.org/2000/svg}"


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
            words += len(re.findall(r"[A-Za-z0-9]+", txt))
    return words


def main() -> None:
    paths: list[Path] = []
    paths.extend(build_background.build_all())
    paths.extend(build_interactions.build_all())
    paths.extend(build_user_interaction.build_all())
    paths.extend(build_implementation.build_all())

    print(f"Generated {len(paths)} presentation SVGs:\n")
    for path in paths:
        words = validate_svg(path)
        rel = path.relative_to(PRES_ROOT)
        kb = path.stat().st_size / 1024.0
        print(f"  {str(rel):<52}  {words:>3} words  ({kb:>6.1f} KB)")


if __name__ == "__main__":
    main()
