---
name: see2hear-presentation
description: Build reproducible 16:9 Pecha Kucha presentation SVGs, single-line claim titles, and 20-second scripts in the See2Hear house style using Presentation/scripts/svg_kit.py. Use when creating or editing slides for Background, Dataset, Subsystem Interactions, User Interaction, Implementation Details, or Evaluation & Discussion in Presentation/.
---

# See2Hear Pecha Kucha Presentation Skill

Use this skill whenever adding, revising, or reviewing slides in `Presentation/`. All slides in the 30-slide (10:00) deck must share one cohesive visual identity, consistent word concision, technically sharp claim titles, and reproducible stdlib-only Python SVG scripts.

---

## 1. Repository & Pipeline Structure

Plug every new section directly into the existing reproducible pipeline (zero external Python packages — stdlib only):

```text
Presentation/
  scripts/
    svg_kit.py                  # Shared design kit (palette, 31 icons, embedded Lato WOFF2, primitives)
    build_background.py         # Done   Section 0 -> svg/background/       (title + 3 slides)
    build_dataset.py            # Done*  Section 1 -> svg/dataset/          (Video 3 done; Audio 2 TODO)
    build_interactions.py       # Done   Section 2 -> svg/interactions/     (2 slides)
    build_user_interaction.py   # Done   Section 3 -> svg/user_interaction/ (4 slides x photo/ & vector/)
    build_implementation.py     # Done   Section 4 -> svg/implementation/   (8 slides)
    build_evaluation.py         # (TODO) Section 5 -> svg/evaluation/       (7 slides)
    build_final_presentation.py # Master runner: builds SVGs, enforces <=20w cap, exports --png
  svg/<section>/                # Generated 1600x900 SVGs (plus standalone icons in svg/icons/)
  png/<section>/                # Generated 1600x900 PNGs ready to drag into Google Slides
  final_slides.md               # Single source of truth for claim titles, SVG links, and 20s scripts
```

**Integration rule:** Every `build_<section>.py` must expose `build_all() -> list[Path]`, register itself inside `build_final_presentation.py`, and append its slides to `Presentation/final_slides.md`. Run with `--png` to refresh `Presentation/png/<section>/`.

---

## 2. Visual House Style (Exact Tokens in `svg_kit.py`)

Never invent ad-hoc hex colors, external fonts, or matplotlib styles for new final-presentation slides. Import all constants and helpers from `Presentation/scripts/svg_kit.py`:

- **Canvas:** `1600 × 900` (`viewBox="0 0 1600 900"`), pure white `#FFFFFF` background.
- **No embedded slide chrome:** Never put a slide title, slide number, or footer inside an SVG. Claim titles go strictly into the Google Slides title field (and `final_slides.md`).
- **Font:** Embedded Lato Regular (`400`) and Bold (`700`) WOFF2 extracted automatically from `Presentation/reports/svg/architecture.svg` by `SvgCanvas`.
- **Palette:**
  - `NAVY = "#1F2C47"` — primary dark cards & hero blocks (paired with signature left vertical `ORANGE` or `TEAL` accent bar).
  - `ORANGE = "#E07F3F"` (`ORANGE_SOFT = "#FDF3EC"`, `ORANGE_BORDER = "#F2C4A3"`) — primary highlights, active states, slow-track / emphasis bands, icon badges.
  - `TEAL = "#3F8080"` (`TEAL_SOFT = "#E7F2F1"`, `TEAL_BORDER = "#B6D6D3"`) — secondary structure, fast-track / input outlines, arrow labels, supporting accents.
  - `MINT_BG = "#F1F7F5"` (`MINT_BORDER = "#D9E8E4"`) — soft container panels grouping related blocks.
  - `SLATE = "#4D5A70"` / `MUTED_ON_DARK = "#C9D6E2"` — secondary subtitles and muted captions.
  - `DIM_FILL = "#F5F8F7"` / `DIM_BORDER = "#CDD9D6"` / `DIM_TEXT = "#95A4AE"` — inactive/dimmed states.
- **Typography scale:** Minimum `15–16px` eyebrows/pills, `18–20px` subtitles, `24–32px` primary labels, `44–56px` hero numbers/metrics — legible from the back of a lecture hall.
- **Charts & eval graphs (for Dataset / Evaluation):** Draw clean native SVG bar charts, grouped bars, confusion grids, and latency comparisons directly on `SvgCanvas` using `NAVY`, `TEAL`, and `ORANGE` (matching the exact Lato font and rounded card aesthetic of the rest of the deck). Never drop unstyled raw matplotlib defaults onto a slide.

---

## 3. Visual Concision & Icon-First Rules (**≤ 20 Words MAX**)

Every SVG **MUST stay at 20 words MAXIMUM — ideally under 10 words**. Let icons, real photos, waveforms, charts, and visual layouts carry the picture while the **20-second spoken transcript** fills in all context:

1. **Icon-first replacement wherever self-evident:** Use the 31 crisp stroked vector icons in `svg_kit.py` (also exported standalone to `Presentation/svg/icons/`):
   - Universal icons (`mic`, `camera`, `eye`, `speaker`, `vibrate`, `washroom`, `restaurant`, `gate`, `plane`, `wifi_off`, `check`, `cross`, `retry`, `lock`, `← ↑ →`) replace words completely (**0 words**).
   - Abstract engineering concepts (`YOLO11n`, `Parser`, `Qwen2.5-1.5B`, `+450 Synth`, `5–15 m`, `2 / 2`) pair an icon with a **1–2 word technical anchor** so viewers never have to guess.
2. **Icon-only wayfinding chrome (0 words):** Use `draw_step_bar` (4 icon circles) and `draw_zoom_breadcrumb` (4 icon circles) so wayfinding adds **0 words**, and `draw_subsystem_minimap` (4 subsystem icons + 1-word names = **4 words total**).
3. **No sentences or prose subtitles:** Never put full sentences, bullet lists, or explainer subtitles inside boxes. For spoken examples (`04_language_feedback`), show 2–3 word snippets and speak the full verbatim line aloud.
4. **One consistent unit convention per slide:** Never mix `Med` on one tile and `5–15 m` on another.
5. **Show mechanics visually:** Draw 2 layered overlapping frames (`t1`, `t2`), actual ramping haptic waveforms, real airport frames, and clean native SVG bar charts instead of text boxes.
6. **Strict technical honesty:** Match the shipped codebase and real measurements. Never claim unmeasured physical-iPhone latency as measured, never fabricate numbers, and position See2Hear accurately as an **adapted Approach 1 task-specific on-device pipeline** (never a hybrid VLR).
7. **Automated enforcement:** `build_final_presentation.py` fails automatically if any managed SVG exceeds **20 words**.

---

## 4. Slide Title Spec ("Easy to Read, Not Simple")

- **Length:** **7–9 words** — fits cleanly on **one single line** in Google Slides.
- **Vocabulary:** Retain crisp engineering precision (`Core ML`, `YOLO11n`, `Qwen2.5`, `Core Haptics`, `majority voting`, `macro F1`, `p95 latency`) — remove filler words, never water down the technical claim.
- **Structure:** Assertion / claim format (`mechanism → effect` or `evidence → takeaway`), e.g.:
  - *Good:* `Centering lock and majority voting filter motion blur` (8 words)
  - *Good:* `On-device Qwen2.5 resolves ambiguous queries through dialogue` (7 words)
  - *Bad:* `How our language subsystem handles user queries using Qwen2.5` (topic label, not a claim; too long)
  - *Bad:* `Language model` (too simple, no claim)
- **Step cues:** Use concise prefixes (`Step 1 — Query: ...`) only for ordered multi-slide walkthroughs; use pure claims everywhere else.

---

## 5. 20-Second Transcript Spec

- **Word count:** **48–52 words per slide** (~19–20 seconds at natural 150 WPM, leaving ~1 second before auto-advance).
- **Complement, never duplicate:** Guide the viewer's eye through the visual and explain *why* the design choice or result matters; do not read labels verbatim.
- **Signpost transitions:** Open each slide with a brief orienting bridge (`"Next, ..."`, `"Zooming into ..."`, `"On the held-out airport video, ..."`) so listeners can easily follow or rejoin.

---

## 6. Starter Template for a New Section Script

```python
"""Generate Section X (<Name>) presentation SVGs."""
from __future__ import annotations
from pathlib import Path
from svg_kit import (
    NAVY, ORANGE, ORANGE_SOFT, ORANGE_BORDER, TEAL, TEAL_SOFT,
    SLATE, MUTED_ON_DARK, WHITE, SVG_OUT, SvgCanvas,
)

OUT_DIR = SVG_OUT / "<section>"


def build_01_example() -> Path:
    c = SvgCanvas(aria_label="Concise accessible summary of the figure.")
    c.mint_panel(55, 55, 1490, 790, rx=28)
    # Build clean visual blocks, charts, arrows, icons using c.* helpers
    return c.save(OUT_DIR / "01_example.svg")


def build_all() -> list[Path]:
    return [build_01_example()]


if __name__ == "__main__":
    for p in build_all():
        print("Built", p)
```

Then register `build_<section>.build_all()` inside `Presentation/scripts/build_final_presentation.py`.

---

## 7. Mandatory Verification Workflow (Never Skip Visual Inspection)

Before declaring any new or modified slide complete, run all four checks:

1. **Regenerate SVGs, enforce `≤ 20 words`, and export `Presentation/png/`:**
   ```sh
   python3 Presentation/scripts/build_final_presentation.py --png
   ```
2. **Validate `Presentation/final_slides.md` titles (7–9 words), scripts (45–54 words), and SVG links:**
   ```sh
   python3 -c '
   import re, pathlib
   md = pathlib.Path("Presentation/final_slides.md").read_text(encoding="utf-8")
   titles = re.findall(r"^\*\*Slide title:\*\*\s*(.+)$", md, re.M)
   scripts = re.findall(r"^\*\*20-second script:\*\*\s*(.+)$", md, re.M)
   links = re.findall(r"\((svg/[^)]+\.svg)\)", md)
   assert len(titles) == len(scripts)
   for i, (t, s) in enumerate(zip(titles, scripts), 1):
       print(f"Slide {i:>2}: title={len(t.split()):>2}w | script={len(s.split()):>2}w | {t}")
   for rel in links:
       assert (pathlib.Path("Presentation") / rel).exists(), f"Missing {rel}"
   print(f"Verified {len(titles)} slides and {len(links)} SVG links.")
   '
   ```
3. **Render every new/modified SVG at exact `1600×900` and inspect the PNG visually:**
   ```sh
   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
     --headless=new --disable-gpu --hide-scrollbars \
     --window-size=1600,900 --screenshot=/tmp/preview.png \
     "file:///Users/Shared/capstone/Presentation/svg/<section>/<slide>.svg"
   ```
   Open every rendered PNG with `read_file` and check strictly for:
   - Zero text clipping or element overlap (especially near pills, arrowheads, and card borders)
   - Symmetric alignment and ≥ 30% open whitespace
   - Instant visual hierarchy (primary focal point readable in < 3 seconds)
   - Consistent units/notation and accurate representation of the codebase/data
4. **Repo lint check (per `AGENTS.md`):**
   Run `./scripts/lint.sh` and explicitly report if `swiftlint` is unavailable in the environment.
