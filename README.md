<p align="center">
  <img src="site/assets/app-icon.svg" width="96" alt="See2Hear app icon" />
</p>

<h1 align="center">See2Hear</h1>

<p align="center">
  On-device iOS airport sign wayfinding for low-vision passengers.
</p>

<p align="center">
  <a href="https://lee-hanhee.github.io/See2Hear/">Project Page</a> ·
  <a href="site/assets/See2Hear_Final_Report.pdf">Final Report (PDF)</a> ·
  <a href="#how-it-works">How It Works</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#repository-structure">Structure</a> ·
  <a href="#how-to-run">How to Run</a>
</p>

---

See2Hear is an iOS 17+ SwiftUI app (~3,100 lines of Swift 6) developed with **DeafAI Inc.** for the boarding area of the **Region of Waterloo International Airport (`CYKF`)**, where human airport assistance is often unavailable once a passenger reaches the gate. A passenger speaks a destination (**washroom**, **restaurant**, or **gate 1–6**), sweeps the iPhone guided by ramping haptics, and hears the sign's direction and distance band read aloud—running fully offline after initial setup with VoiceOver Magic Tap support and zero recurring costs.

---

## How It Works

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="site/assets/02_user_interaction_4step.png" />
    <img src="site/assets/system_pipeline.gif" alt="Four-step See2Hear walkthrough: (1) Ask — passenger speaks 'Find a restaurant' and the assistant confirms Restaurant; (2) Sweep &amp; Feel — sweeping spots the sign and ramps guiding haptics toward center; (3) Center &amp; Read — a high haptic pulse cues holding steady while See2Hear reads the sign; (4) Hear Answer — haptics stop and speech announces 'Restaurant sign is less than 5 meters away. Follow the arrow to the left.'" />
  </picture>
</p>

1. **Ask:** Speak a destination (e.g., *"Find a restaurant"*); the app confirms the target.
2. **Sweep & Feel:** Pan the phone across overhead signs; guiding haptics strengthen as the sign nears center.
3. **Center & Read:** Hold steady during the high-intensity pulse while See2Hear reads the sign.
4. **Hear Answer:** Haptics stop and speech announces the direction and distance band.

---

## Architecture

Four Swift subsystems under [`See2Hear/`](See2Hear) communicate through shared types in [`See2Hear/Contracts/`](See2Hear/Contracts):

<p align="center">
  <img src="site/assets/01_system_architecture.png" alt="See2Hear system architecture: Microphone feeds Language, Language outputs speech to Speaker, Camera feeds Orchestration, Language and Vision exchange bidirectionally with Orchestration, and Orchestration drives Haptic." />
</p>

- **Orchestration** — Runs a four-state coordinator (Listening, Searching, Reading, Speaking; [`docs/orchestration-state-transitions.svg`](docs/orchestration-state-transitions.svg)) routing camera frames, tracking, and feedback dispatch.
- **Vision** — Runs specialized Core ML models (`YOLO11n` detectors, `MobileNetV3-Small` sign readers, and a custom ~11k-parameter 3-branch distance network) at ~29 FPS on iPhone 17 Pro.
- **Language** — Combines on-device `SFSpeechRecognizer`, a fast rule-based parser with lazy-loaded 4-bit `Qwen3-0.6B` (MLX) fallback for ambiguous requests, and deterministic interruptible TTS templates (<1 s response latency).
- **Haptic** — Drives `CHHapticEngine` with a linear 3%–75% aiming ramp and a 2-second 100% hold-steady pulse.

---

## Final Report

Read the full 14-page final report: **[`See2Hear_Final_Report.pdf`](site/assets/See2Hear_Final_Report.pdf)** *(also hosted on the [Project Page](https://lee-hanhee.github.io/See2Hear/assets/See2Hear_Final_Report.pdf))*.

The report documents the entire project in detail:
- **Problem & requirements:** Bridging the boarding-area wayfinding gap at `CYKF` with fully on-device, zero-recurring-cost interaction.
- **Datasets:** 12 airport walkthrough videos (`1,100` train / `100` held-out test frames) and `296` Kokoro-82M synthesized spoken-query clips across three voices and noise conditions.
- **Architecture & evaluation:** Modular subsystem design, vision benchmarks (`95.4%` sign detection at `IoU ≥ 0.5`, `83.8%` overall frame accuracy, `58.5%` end-to-end positive-frame success), language accuracy (`100%` keyword parser, `70%` LLM fallback, `82%` overall), and integration testing (`~29 FPS`, `<1 s` voice latency).
- **Discussion & roadmap:** Comparison against Seeing AI, Be My Eyes, and Aira, current limitations, and next steps (expanded datasets, Android support, and low-vision usability testing via CNIB).

---

## Repository Structure

| Path | Description |
| --- | --- |
| [`See2Hear/`](See2Hear) | iOS app source (`Contracts/`, `Orchestration/`, `Vision/`, `Language/`, `Haptic/`). |
| [`See2HearTests/`](See2HearTests) | Swift Testing unit tests, vision benchmark, and opt-in spoken-clip tests. |
| [`vision_experiments/`](vision_experiments) | Python reference pipeline, training/export scripts, and bundled Core ML / ONNX models. See [`vision_experiments/README.md`](vision_experiments/README.md). |
| [`test_data/`](test_data) | Held-out `CYKF` walkthrough video (`IMG_8458.MOV`), annotated frames, and `labels.json`. |
| [`test_tts/`](test_tts) | Synthetic spoken-query audio suites, rubric, and evaluation results. See [`test_tts/round2/README.md`](test_tts/round2/README.md). |
| [`site/`](site) | Static GitHub Pages companion site ([lee-hanhee.github.io/See2Hear](https://lee-hanhee.github.io/See2Hear/)). |
| [`scripts/`](scripts) | Strict lint (`lint.sh`), macOS Core ML benchmark (`benchmark-vision.sh`), and language eval script. |

---

## How to Run

### Prerequisites

- **macOS** with **Xcode 16+** (Swift 6, iOS 17+ SDK)
- **Physical iPhone** running iOS 17+ (iPhone 13+ recommended) for live camera, Core Haptics, and MLX execution *(unit tests run on iOS Simulator)*
- **SwiftLint** (`brew install swiftlint`) for linting
- **Python 3.10** *(optional)* for the vision reference pipeline

All Core ML models and the test video are tracked in git; no separate vision download is needed.

### 1. Run the iOS App

1. Open `See2Hear.xcodeproj` in Xcode and let Swift Package Manager resolve `mlx-swift-lm` (`>= 2.25.0`).
2. Under **See2Hear → Signing & Capabilities**, select your Apple **Development Team** and set a **Bundle Identifier** if needed.
3. Run (`⌘R`) on a connected iPhone and allow **Camera**, **Microphone**, and **Speech Recognition**.
4. **Cache the LLM once while online:** `mlx-community/Qwen3-0.6B-4bit` downloads on the first ambiguous query that bypasses the rule parser. Tap **Test** while online and ask *"Where is my gate?"* until it replies *"Which gate number?"*. Subsequent runs work offline.
5. Choose a mode on the start screen:
   - **Test** — Replays `IMG_8458.MOV` using the airport-trained models.
   - **Real** — Uses the live camera with the `_printed` fine-tuned models for printed signs (`vision_experiments/printed/printed_signs.pdf`). For live on-site `CYKF` testing, switch `liveVision` in `See2Hear/See2HearApp.swift` to `CoreMLSignRecognizer()`.
   - **Beep Test / Beep Real** — Repeats a short buzz while the target is centered.
   - **Boxes** — Full-screen detection preview with toggleable categories and FPS counter.

### 2. Lint, Tests & Vision Benchmark

```sh
./scripts/lint.sh

xcodebuild test -project See2Hear.xcodeproj -scheme See2Hear \
  -destination 'platform=iOS Simulator,name=<simulator>'

./scripts/benchmark-vision.sh
```

### 3. Python Reference Pipeline (Optional)

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r vision_experiments/requirements.txt
.venv/bin/python vision_experiments/test_pipeline.py
.venv/bin/python vision_experiments/evaluate.py --replay --output /tmp/see2hear-evaluation.json
```

---

## Acknowledgments & License

Built by **Ashmita Bhattacharyya, Gabriel Wu, Gordon Tan, and Hanhee Lee** (Division of Engineering Science, University of Toronto) with **DeafAI Inc.** in coordination with the **Region of Waterloo International Airport (`CYKF`)**.

Source code is licensed under the [MIT License](LICENSE). See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) for pre-trained model and dependency licenses (including AGPL-3.0 for YOLO11n detector weights).
