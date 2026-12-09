# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

See2Hear is an iOS 17+ SwiftUI app (Swift 6, iPhone 13+) that helps a blind or low-vision airport passenger find a sign. The passenger speaks a request (washroom, restaurant, or gate 1–6). The app then guides them to point the camera with haptics, reads the sign on-device, and speaks the result. The repo also holds the Python training and evaluation pipeline for the vision models (`vision_experiments/`) and the images used by the README and project site (`site/assets/`).

`AGENTS.md` contains the team's agent rules. They apply here too: make minimal changes, trust `Contracts/` and validate only at external boundaries (audio, transcripts, LLM replies, camera frames), use exhaustive `switch` on project enums, never silence lint with misleading defaults, and write outcome-focused Swift Testing tests. Run lint and the relevant tests before finishing, and report any checks that could not run.

## Commands

```sh
./scripts/lint.sh                 # SwiftLint --strict over See2Hear/ and See2HearTests/ (same check as CI); needs `brew install swiftlint`
./scripts/benchmark-vision.sh     # macOS: compiles the 9 .mlpackages + Contracts/ + Vision/ with swiftc and runs the held-out benchmark
```

The `.swiftlint.yml` uses `only_rules`, so it enables only a small fixed set of rules (force_try, force_cast, trailing whitespace/newline, and so on).

Tests use Swift Testing (`import Testing`, `@Test`, `#expect`/`#require`), not XCTest. There is a single `See2Hear` scheme. Run them with xcodebuild:

```sh
xcodebuild test -project See2Hear.xcodeproj -scheme See2Hear \
  -destination 'platform=iOS Simulator,name=<simulator>'
# single suite or test:
  -only-testing:See2HearTests/OrchestrationTests
  -only-testing:See2HearTests/OrchestrationTests/successfulRound()
```

`VisionModelTests.heldOutBenchmark()` is the on-device benchmark. To run it optimized, use `-configuration Release -destination 'platform=iOS,id=<device-id>' ENABLE_TESTABILITY=YES`.

Python reference pipeline (Python 3.10, run from the repo root):

```sh
python3 -m venv .venv && .venv/bin/python -m pip install -r vision_experiments/requirements.txt
.venv/bin/python vision_experiments/test_pipeline.py
.venv/bin/python vision_experiments/evaluate.py --replay --output /tmp/see2hear-evaluation.json
.venv/bin/python vision_experiments/vision.py test_data/vision/frames/frame_000591.png gate --gate 5 --details
```

Training uses separate requirement files (`detection/train-requirements.txt`, `readers/train-requirements.txt`) and the git-ignored `data/` tree. See `vision_experiments/README.md`.

## Architecture

The app has four subsystems under `See2Hear/`. Each subsystem exposes a protocol, and all of them share value types in `Contracts/` (`SignQuery`, `VisionResult`, `SpeechFeedback`/`SearchFeedbackEvent`, `HapticFeedback`, `CameraFrame`). `See2HearApp.swift` wires the concrete implementations into `SearchCoordinator`. Tests inject fakes for every protocol.

- **Orchestration** (`SearchCoordinator`, `@MainActor @Observable`): owns the session state machine (`Phase`: stopped/starting/listening/searching/reading/speaking/stopping/suspended). It depends on `FrameCapturing` (camera), `SpeechInterfacing`, `VisionModelInvoking`, and `HapticControlling`. `docs/orchestration-state-transitions.svg` diagrams the transitions. One *session* (`start`/`stop`) runs repeated *rounds*, each with its own task. A round goes: listen → announce `searchStarted` → search → read → speak.
  - **Search** (`findSign`): runs `vision.detect` on the latest frame each time the previous call finishes, and drops boxes in `RejectedSigns`. While a candidate is visible it applies `.guiding(closeness:)` haptics, which strengthen linearly as the box nears the frame center (`SignBoundingBox.centeringCloseness`). `SightingStreak` confirms a candidate once the same sign (overlapping boxes) has stayed horizontally centered (box center within 15% of the frame width of the middle, and between 20% and 80% of the frame height) for `confirmationDuration` (1 s of frame time); misses or off-center frames shorter than 0.5 s are tolerated. The read then uses its two latest sightings. Every `searchReminderInterval` (10 s) a `stillSearching` reminder plays in a background task while detection continues; finding a sign cancels it. The session's greeting ("Where do you want to go?") likewise plays while the first round already listens.
  - **Read** (`readWithPulse`): starts the high haptic pulse (2 s by default) and runs `readSign` + `estimateDistance` on the 2 sighting frames themselves, without capturing new frames. `SignBatch` decides a value only when more than half of the reads agree, so both reads must agree. The outcome is one of three: speak the result, wrong gate (reject that sign and search again), or unreadable gate (search again for a new pair, up to 3 attempts, then `recognitionFailed`).
  - Errors: cancelling a round returns to listening. Resource errors (`CaptureError.permission/.unavailable`, `VisionModelError.missingModel/.unexpectedOutput`) or errors during listening end the session as `suspended(reason)`. The app stops and resumes the coordinator on scene-phase changes and on camera/audio interruptions.
  - `SignTracking.swift` holds the pure tracking logic (`TrackedSign`, `RejectedSigns`, `SightingStreak`, `SignBatch`), which is the easiest code to unit-test.
- **Vision** (`CoreMLSignRecognizer`): implements `VisionModelInvoking` (independent `detect` / `readSign` / `estimateDistance` calls; Orchestration uses these) and `SignRecognizing` (`locate` fast track and `readDetails` slow track; used by the tests and benchmark). Each category has 3 Core ML models: a YOLO11n detector, a MobileNetV3 sign reader (gate digit 1–6 or arrow), and a near/medium/far distance net. The `.mlpackage` files are **not** under `See2Hear/`. The Xcode project references them directly from `vision_experiments/{detection,readers}/models/`, so retraining or exporting there changes the app. Input frames must be upright, unmirrored RGB, and boxes are in top-left source pixels. The Python code in `vision_experiments/` is the reference implementation. Swift and ONNX results are expected to match its thresholds and counts.
- **Language** (`SpeechInterface`): `listenForQuery()` runs a multi-turn conversation. `SFSpeechRecognizer` captures each utterance. An on-device MLX LLM (`mlx-community/Qwen3-0.6B-4bit`, thinking disabled, via the `mlx-swift-lm` SPM package) must reply with strict JSON (`clarify` or `ready`), which `decodeConversationReply` validates. Clarifications are spoken back via `AVSpeechSynthesizer`. Listening and speaking share one `.playAndRecord` audio session (`SharedAudioSession`, reference-counted), so speech never cuts off the microphone; new speech supersedes speech still playing, and `UtteranceTranscript(echo:)` drops leading greeting words the microphone picked up. `speak(_:)` renders a `SpeechFeedback` to text in `FeedbackHelpers.formatFeedback`. The pure conversation loop (`resolveQueryConversation`) takes capture/respond/speak closures so tests can script it.
- **Haptic** (`HapticController`): `apply(.off/.guiding(closeness:)/.high)` returns immediately. It plays one continuous, looping buzz: reapplying the same strength keeps it steady, and guiding levels change its intensity without restarting it.

**Beep modes** (`SearchCoordinator(behavior: .beep)`, "Beep Test"/"Beep Real" buttons): after confirming the spoken request, the round never reads or speaks; a short strong buzz repeats (~every 0.5 s) while the target's center is in `SignBoundingBox.beepZone` (45–55% across, 20–80% down) and, for gates, reads as the requested number. **Boxes mode** (`BoxPreviewSession`): test video full screen with toggleable Gate 5 / Restaurant / Washroom boxes, no speech or haptics.

**Test and Real modes**: the start screen presents five full-width high-contrast buttons (**Test**, **Real**, **Beep Test**, **Beep Real**, and **Boxes**). `See2HearApp` builds one `SearchCoordinator` per voice mode (plus `BoxPreviewSession` for Boxes), sharing the speech, vision, and haptic instances so only one runs at a time. Real uses `CameraCapture`. Every live-camera mode (Real, Beep Real, Boxes with Live camera) uses `CoreMLSignRecognizer(variant: "_printed")`: the detectors and sign readers fine-tuned on printed signs (`vision_experiments/printed/`, bundled through the synchronized `models/coreml` folder), falling back to the originals for any missing model; distance networks are always the originals. Test-video modes use the original models. Test uses `TestVideoPlayback` instead of the camera. It plays `test_data/vision/IMG_8458.MOV` at `TestVideoPlayback.playbackRate` (0.7×), rewinds it for every new request, and keeps playing (and updating the preview) while the app reads a sign or speaks.

Source folders are Xcode file-system-synchronized groups, so new `.swift` files under `See2Hear/` or `See2HearTests/` are picked up without editing `project.pbxproj`. Test fixtures (`test_data/vision/frames`, `labels.json`) and `vision_experiments/apple/Benchmark.swift` are explicit project references.
