"""Refresh the frame-distribution section without changing the original matrices."""

from collections import Counter
from html import escape
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
LABELS = HERE.parents[1] / "test_data/vision/labels.json"
FIGURE = HERE / "vision-confusion-matrices.svg"
SECTION_ID = "held-out-frame-distribution"


def update():
    frames = json.loads(LABELS.read_text())["frames"]
    categories = ("washroom", "restaurant", "gate")
    counts = Counter()
    positive_frames = empty_frames = unresolved_frames = overlapping_frames = 0
    for frame in frames.values():
        labels = frame["labels"]
        present = [category for category in categories if labels.get(category, {}).get("object_present") is True]
        counts.update(present)
        if present:
            positive_frames += 1
            overlapping_frames += len(present) > 1
        elif all(labels.get(category, {}).get("object_present") is False for category in categories):
            empty_frames += 1
        else:
            unresolved_frames += 1
    assert positive_frames + empty_frames + unresolved_frames == len(frames)

    def text(x, y, value, size=12, color="#435966", weight=400, anchor="start"):
        return (f'<text x="{x}" y="{y}" font-family="DejaVu Sans" '
                f'font-size="{size}" font-weight="{weight}" fill="{color}" '
                f'text-anchor="{anchor}">{escape(str(value))}</text>')

    parts = [f'<g id="{SECTION_ID}">',
             '<rect x="0" y="1000.8" width="921.6" height="279.2" fill="#ffffff"/>',
             '<line x1="34.56" y1="1015" x2="887.04" y2="1015" stroke="#d9e8e4"/>',
             text(34.56, 1043, f"4. Sign distribution across {len(frames)} held-out frames", 18, "#16343e", 700),
             text(34.56, 1067, "Positive annotations by category; one frame can contain multiple sign types.", 11)]
    cards = [("Washroom", counts["washroom"]), ("Restaurant", counts["restaurant"]),
             ("Gate", counts["gate"]), ("Nothing (confirmed)", empty_frames)]
    for i, (label, count) in enumerate(cards):
        x = 34.56 + i * 218
        parts += [f'<rect x="{x}" y="1086" width="198" height="96" rx="10" fill="#eef5f4"/>',
                  text(x + 99, 1111, label, 12, "#435966", 700, "middle"),
                  text(x + 99, 1158, count, 32, "#13655f", 700, "middle")]
    parts += [text(34.56, 1207,
                   f"{positive_frames} frames with a positive label  ·  {empty_frames} confirmed empty  ·  {unresolved_frames} unresolved", 12, "#16343e", 700),
              text(34.56, 1230,
                   f"{overlapping_frames} frames contain multiple sign types. Nothing requires all three categories to be explicitly absent.", 10.5),
              text(34.56, 1251,
                   f"The {unresolved_frames} unresolved frames have no positive annotation, but at least one category was omitted from evaluation.", 10.5),
              '</g>']
    raw = FIGURE.read_text()
    raw = re.sub(rf'\s*<g id="{SECTION_ID}">.*?</g>', '', raw, flags=re.S)
    raw = re.sub(r'(<svg\b[^>]*\bheight=")[^"]+("[^>]*\bviewBox=")([^"]+)(")',
                 lambda m: m[1] + '1280pt' + m[2] + '0 0 921.6 1280' + m[4], raw, count=1)
    raw = raw.replace('</svg>', '\n' + '\n'.join(parts) + '\n</svg>')
    FIGURE.write_text(raw)
    print(dict(counts), {"confirmed_empty": empty_frames, "unresolved": unresolved_frames})


if __name__ == "__main__":
    update()
