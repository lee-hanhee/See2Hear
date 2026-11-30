# Final Presentation — Remaining Slides & Tasks (`TODO`)

**Format:** Pecha Kucha — **30 slides total**, 20 seconds per slide (10:00 exact).  
**Completed so far (14/30 slides):** Subsystem Interactions (2), User Interaction (4), Implementation Details (8) → see [final_slides.md](final_slides.md).  
**Remaining (16/30 slides):** Background (4) + Dataset (4) + Evaluation & Discussion (8).  
**Style & build instructions:** Follow [SKILL.md](SKILL.md) so all new SVGs plug into `Presentation/scripts/build_final_presentation.py` and `Presentation/final_slides.md`.

---

## 1. Background & Problem Description (4 slides)
> **Budget note:** Cut Background down to 2–3 slides if Evaluation & Discussion cannot fit in 8 slides (total must stay **30 slides**).

- [ ] Reuse and update key problem framing from the progress report (Waterloo International Airport `YKF` context, DeafAI client goals, smartphone-only / offline / latency constraints).
- [ ] Frame the two architecture families from the proposal (Approach 1: task-specific pipelines vs. Approach 2: unified VLR models) leading smoothly into See2Hear's adapted Approach 1 design.
- [ ] Build 4 SVGs via `Presentation/scripts/build_background.py` → `Presentation/svg/background/`.
- [ ] Add claim titles and 20-second scripts (~48–52 words each) to `Presentation/final_slides.md`.

---

## 2. Dataset (4 slides)

### 2A. Text & Audio Query Dataset (2 slides)
- [x] Generate query text covering supported requests and edge cases (`test_tts/queries.csv` — 100 rows: washroom, restaurant, numbered gates, missing gate numbers, unsupported queries).
- [x] Run TTS synthesis on Modal via Hugging Face model (`hexgrad/Kokoro-82M` in `test_tts/generate_audio.py`, multiple American/British male & female voices checked against model card → `test_tts/audio/mp3/`).
- [ ] Review all edge cases (good vs. rejected queries; washroom / restaurant / gate-with-number / gate-without-number / unsupported gate numbers).
- [ ] Mix ambient airport environment noise into TTS clips using `librosa`.
- [ ] Build 2 SVGs covering query taxonomy & noisy-audio synthesis pipeline.

### 2B. Video Sign Dataset (2 slides)
- [x] Curate Waterloo Airport video splits & clean annotated frames (`test_data/vision/labels.json`, 11 training videos + 1 held-out test video `IMG_8458.MOV`, zero shared frame hashes).
- [ ] Build 2 SVGs summarizing video-level splits, class counts (washroom / restaurant / gate), and real annotated frame examples.
- [ ] Combine 2A + 2B into `Presentation/scripts/build_dataset.py` → `Presentation/svg/dataset/` and add titles + 20-second scripts to `Presentation/final_slides.md`.

---

## 3. Evaluation & Discussion (8 slides)

### Pending Experiments & Measurements
- [x] Vision held-out benchmark & Apple Core ML latency (`vision_experiments/evaluation.json`, `vision_experiments/README.md`, `vision_experiments/apple/`).
- [ ] Run Language subsystem evaluation on clean & airport-noise-mixed TTS clips (intent accuracy, clarification success, false-accept rate on unsupported queries, latency).
- [ ] Run end-to-end tests with airport videos (measure end-to-end latency, completion rate, and check additional reliability metrics).
- [ ] Gather holistic comparison data against existing apps (Approach 1 task-specific apps & Approach 2 unified VLR apps: offline capability, latency, accuracy, eyes-free usability).

### Slides & Narrative (intertwine discussion with evaluation graphs)
- [ ] Vision & Language subsystem accuracy + latency graphs (honest about hardware tested — e.g., M5 vs. physical iPhone).
- [ ] End-to-end video evaluation results + latency breakdown.
- [ ] Holistic comparison with other assistive apps.
- [ ] Usefulness to client (**DeafAI Inc.**) and broader industry (**CNIB** / low-vision air travel).
- [ ] Limitations (single airport recording, gate IDs 1–6, distance-band confusion, unmeasured sustained iPhone thermals if still pending).
- [ ] Conclusions & future directions.
- [ ] Build 8 SVGs via `Presentation/scripts/build_evaluation.py` → `Presentation/svg/evaluation/` and add titles + 20-second scripts to `Presentation/final_slides.md`.

---

## Final Deck Assembly Check
- [ ] Register `build_background`, `build_dataset`, and `build_evaluation` in `Presentation/scripts/build_final_presentation.py`.
- [ ] Confirm total slide count in `Presentation/final_slides.md` equals **30 slides** (10:00 at 20 s/slide).
- [ ] Pick final User Interaction variant (`svg/user_interaction/photo/` vs. `svg/user_interaction/vector/`).
- [ ] Render and visually inspect every new SVG at `1600×900` before importing into Google Slides.
