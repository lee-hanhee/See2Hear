# Final Presentation — Remaining Slides & Tasks (`TODO`)

**Format:** Pecha Kucha — **30 slides total**, 20 seconds per slide (10:00 exact).  
**Completed so far (21/30 slides):** Title + Background (4), Subsystem Interactions (2), User Interaction (4), Implementation Details (8), Video Sign Dataset (3) → see [final_slides.md](final_slides.md).  
**Remaining (9/30 slides):** Audio Query Dataset (2) + Evaluation & Discussion (7–8; trim 1 slide if needed to hit 30 exact).  
**Style & build instructions:** Follow [SKILL.md](SKILL.md) (strict **≤ 20 words** per SVG, icon-first, `--png` export) so all new SVGs plug into `Presentation/scripts/build_final_presentation.py` and `Presentation/final_slides.md`.

---

## 1. Background & Problem Description (4 slides) — DONE
- [x] Reuse and update key problem framing from the progress report (Waterloo International Airport `YKF` context, DeafAI client goals, smartphone-only / offline / latency constraints).
- [x] Frame the two architecture families from the proposal (Approach 1: task-specific pipelines vs. Approach 2: unified VLR models) leading smoothly into See2Hear's adapted Approach 1 design.
- [x] Build 4 SVGs via `Presentation/scripts/build_background.py` → `Presentation/svg/background/` + `Presentation/png/background/`.
- [x] Add claim titles and 20-second scripts (~48–52 words each) to `Presentation/final_slides.md`.

---

## 2. Dataset (5 slides total: 3 Video DONE + 2 Audio TODO)

### 2A. Text & Audio Query Dataset (2 slides)
- [x] Generate query text covering supported requests and edge cases (`test_tts/queries.csv` — 100 rows: washroom, restaurant, numbered gates, missing gate numbers, unsupported queries).
- [x] Run TTS synthesis on Modal via Hugging Face model (`hexgrad/Kokoro-82M` in `test_tts/generate_audio.py`, multiple American/British male & female voices checked against model card → `test_tts/audio/mp3/`).
- [ ] Review all edge cases (good vs. rejected queries; washroom / restaurant / gate-with-number / gate-without-number / unsupported gate numbers).
- [ ] Mix ambient airport environment noise into TTS clips using `librosa`.
- [ ] Build 2 SVGs covering query taxonomy & noisy-audio synthesis pipeline in `Presentation/scripts/build_dataset.py` and add titles + 20-second scripts to `Presentation/final_slides.md`.

### 2B. Video Sign Dataset (3 slides) — DONE
- [x] Curate Waterloo Airport video splits & clean annotated frames (`test_data/vision/labels.json`, 11 training videos + 1 held-out test video `IMG_8458.MOV`, zero shared frame hashes).
- [x] Build 3 SVGs summarizing public dataset limits, video-level splits, 4 real annotated frame examples + distance bands & +450 synthetic gate headers, and class/distance distribution (`Presentation/scripts/build_dataset.py` → `Presentation/svg/dataset/` + `Presentation/png/dataset/`).
- [x] Add claim titles and 20-second scripts (~48–52 words each) to `Presentation/final_slides.md`.

---

## 3. Evaluation & Discussion (7–8 slides)

### Pending Experiments & Measurements
- [x] Vision held-out benchmark & Apple Core ML latency (`vision_experiments/evaluation.json`, `vision_experiments/README.md`, `vision_experiments/apple/`).
- [x] Language on-device Round 2 evaluation on iPhone 15 Pro Max (`test_tts/round2/results/summary.md` — 224 PASS / 49 FAIL / 23 NOT RUN; 111 fast parser, 113 Qwen2.5-1.5B, 0 parser errors).
- [ ] Complete airport-noise-mixed TTS Language evaluation (intent accuracy, clarification success, false-accept rate on unsupported queries, latency).
- [ ] Run end-to-end tests with airport videos (measure end-to-end latency, completion rate, and check additional reliability metrics).
- [ ] Gather holistic comparison data against existing apps (Approach 1 task-specific apps & Approach 2 unified VLR apps: offline capability, latency, accuracy, eyes-free usability).

### Slides & Narrative (intertwine discussion with evaluation graphs)
- [ ] Vision & Language subsystem accuracy + latency graphs (honest about hardware tested — e.g., M5 vs. physical iPhone).
- [ ] End-to-end video evaluation results + latency breakdown (including Test vs. Real mode harness if relevant).
- [ ] Holistic comparison with other assistive apps.
- [ ] Usefulness to client (**DeafAI Inc.**) and broader industry (**CNIB** / low-vision air travel).
- [ ] Limitations (single airport recording, gate IDs 1–6, distance-band skew — zero near gates / zero far restaurants, unmeasured sustained iPhone thermals if still pending).
- [ ] Conclusions & future directions.
- [ ] Build SVGs via `Presentation/scripts/build_evaluation.py` → `Presentation/svg/evaluation/` and add titles + 20-second scripts to `Presentation/final_slides.md`.

---

## Final Deck Assembly Check
- [x] Register `build_background` and `build_dataset` in `Presentation/scripts/build_final_presentation.py` with `--png` export to `Presentation/png/`.
- [ ] Register `build_evaluation` in `Presentation/scripts/build_final_presentation.py`.
- [ ] Confirm total slide count in `Presentation/final_slides.md` equals **30 slides** (10:00 at 20 s/slide).
- [ ] Pick final User Interaction variant (`png/user_interaction/photo/` vs. `png/user_interaction/vector/`).
- [ ] Render and visually inspect every new SVG at `1600×900` before importing into Google Slides.
