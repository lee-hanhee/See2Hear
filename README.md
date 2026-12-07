# See2Hear

**Point. Feel. Hear.** — On-device iOS wayfinding for blind and low-vision airport passengers.

See2Hear is an iOS 17+ SwiftUI app (Swift 6, iPhone 13+) developed for Waterloo International Airport (`YKF`). A passenger speaks a destination (**washroom**, **restaurant**, or **gate 1–6**), sweeps the phone guided by ramping haptics, and hears the sign's direction and distance band read aloud—running entirely on-device with no cloud backend.

---

## Architecture

See2Hear follows a modular, task-specific on-device architecture built around four subsystems that communicate through shared contracts in [`See2Hear/Contracts/`](See2Hear/Contracts):

![See2Hear System Architecture](Presentation/png/interactions/01_system_architecture.png)

- **Orchestration** — Coordinates the end-to-end session lifecycle, feeds camera frames to Vision, and triggers haptic and spoken feedback.
- **Vision** — Runs compact Core ML models on-device to detect target signs, read gate digits or directional arrows, and estimate near/medium/far distance.
- **Language** — Captures voice queries via on-device speech recognition, resolves intent with a fast parser plus an on-device MLX language model (`Qwen3-0.6B`), and speaks deterministic guidance via text-to-speech.
- **Haptic** — Translates sign alignment into continuous Core Haptics feedback (`off`, closeness-ramped `guiding`, and `high` hold-steady pulses).

### Search Loop & Session Flow

To stay responsive while avoiding misreads from motion blur, Orchestration splits searching into a **fast detection loop** (continuous scanning with guiding haptics) and a **slow verification pass** (reading and distance estimation with a hold-steady pulse before speaking):

![Fast and Slow Loop](Presentation/png/interactions/02_fast_slow_loop.png)

At the session level, the coordinator transitions through five primary states, with built-in recovery for unclear queries, wrong gates, and unreadable frames:

![Orchestration State Flow](Presentation/png/implementation/09_orchestration.png)

---

## Repository Structure

| Path | Description |
| --- | --- |
| [`See2Hear/`](See2Hear) | iOS app source (`Contracts/`, `Orchestration/`, `Vision/`, `Language/`, `Haptic/`). |
| [`See2HearTests/`](See2HearTests) | Swift Testing unit tests and on-device vision benchmark tests. |
| [`vision_experiments/`](vision_experiments) | Python reference pipeline, training/export scripts, and bundled Core ML / ONNX models. See [`vision_experiments/README.md`](vision_experiments/README.md). |
| [`test_data/`](test_data) | Held-out airport walkthrough video (`IMG_8458.MOV`), annotated frames, and labels. |
| [`scripts/`](scripts) | Shared linting (`lint.sh`), macOS Core ML vision benchmark (`benchmark-vision.sh`), and language eval script. |
| [`Presentation/`](Presentation) | Reproducible slide generation scripts, SVGs, and PNGs. See [`Presentation/final_slides.md`](Presentation/final_slides.md). |
| [`docs/`](docs) | Supplementary diagrams and app icon assets. |

---

## How to Run

### Prerequisites

- **macOS** with **Xcode 16+** (Swift 6, iOS 17+ SDK)
- **Physical iPhone** running iOS 17+ (iPhone 13+ recommended) — required for live camera, Core Haptics, and MLX Metal GPU execution *(unit tests can run on iOS Simulator)*
- **Homebrew + SwiftLint** (`brew install swiftlint`) — for linting
- **Python 3.10** *(optional)* — for the vision reference pipeline and presentation asset scripts

> All Core ML vision models and test video assets are tracked directly in git (no Git LFS or separate vision model download is required).

### 1. Run the iOS App (Xcode)

1. Clone the repository and open `See2Hear.xcodeproj` in Xcode.
2. Wait for Swift Package Manager to resolve `mlx-swift-lm` (v2.25.0+).
3. Select the **See2Hear** target → **Signing & Capabilities**, choose your Apple **Development Team**, and update the **Bundle Identifier** if needed.
4. Connect your iPhone, select the **See2Hear** scheme and your device, then press **Run (`⌘R`)**.
5. Grant **Camera**, **Microphone**, and **Speech Recognition** permissions when prompted.
6. **First launch:** Keep the device online briefly so the app can download and cache the on-device language model (`mlx-community/Qwen3-0.6B-4bit`). All subsequent runs work fully offline.
7. Pick a mode on the start screen:
   - **Test** — Replays the bundled airport walkthrough video (`test_data/vision/IMG_8458.MOV`).
   - **Real** — Uses the live iPhone camera.
   - *(**Beep** and **Boxes** modes are also available for focused aiming and detection testing.)*

### 2. Run Tests, Linting & Vision Benchmark

```sh
# Lint (same strict check as CI; requires `brew install swiftlint`)
./scripts/lint.sh

# Unit tests on iOS Simulator (replace <simulator> with an installed simulator name, e.g., "iPhone 16")
xcodebuild test -project See2Hear.xcodeproj -scheme See2Hear \
  -destination 'platform=iOS Simulator,name=<simulator>'

# Core ML vision benchmark on macOS (compiles the 9 .mlpackages + Swift Vision code)
./scripts/benchmark-vision.sh
```

### 3. Run the Python Vision Reference Pipeline (Optional)

From the repository root using Python 3.10:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r vision_experiments/requirements.txt
.venv/bin/python vision_experiments/test_pipeline.py
.venv/bin/python vision_experiments/evaluate.py --replay --output /tmp/see2hear-evaluation.json
```

See [`vision_experiments/README.md`](vision_experiments/README.md) for single-frame CLI usage, model details, and training instructions.

### 4. Regenerate Presentation Figures (Optional)

Requires only Python 3 standard library (no extra packages):

```sh
python3 Presentation/scripts/build_final_presentation.py --png
```

---

## License

This project is licensed under the [MIT License](LICENSE).
