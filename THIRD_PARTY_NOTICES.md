# Third-Party Notices

See2Hear source code is licensed under the [MIT License](LICENSE). Third-party models, libraries, and test tooling included in or downloaded by this repository carry their own licenses:

| Component | Location / Source | License | In iOS App? | Notes |
| --- | --- | --- | --- | --- |
| **See2Hear source** | `See2Hear/`, `See2HearTests/`, `scripts/`, `vision_experiments/*.py` | [MIT](LICENSE) | Yes | Project-owned code. |
| **YOLO11n detector weights** | `vision_experiments/detection/models/*.{mlpackage,onnx}`, `vision_experiments/printed/models/coreml/*_printed.mlpackage` | [AGPL-3.0](vision_experiments/detection/models/LICENSE) | Yes | Fine-tuned from Ultralytics YOLO11n (`vision_experiments/detection/train.py`). |
| **`mlx-community/Qwen3-0.6B-4bit`** | Hugging Face (via `mlx-swift-lm`) | Apache-2.0 | Downloaded on device | Cached locally on the first query that falls back from the fast parser. |
| **`mlx-swift-lm`** | `github.com/ml-explore/mlx-swift-lm` (`>= 2.25.0`) | MIT | Yes | Swift Package Manager runtime for MLX models. |
| **MobileNetV3-Small backbone** | `vision_experiments/readers/models/*_sign.*` | BSD-3-Clause | Derived weights | Fine-tuned from `torchvision` ImageNet weights. |
| **Distance networks** | `vision_experiments/readers/models/*_distance.*` | [MIT](LICENSE) | Yes | Trained from scratch (`vision_experiments/readers/networks.py`). |
| **Kokoro-82M** | `hexgrad/Kokoro-82M` (`test_tts/`) | Apache-2.0 | No (tests only) | Offline synthetic speech generation for tests. |
| **Three.js** | `cdn.jsdelivr.net/npm/three@0.170.0` (`site/`) | MIT | No (web only) | Web project page figure. |
| **Newsreader font** | Google Fonts (`site/`) | SIL OFL 1.1 | No (web only) | Web project page typography. |

For proprietary App Store distribution without AGPL-3.0 obligations, either obtain a commercial YOLO license from Ultralytics or retrain the three detectors on an Apache-2.0 / MIT architecture while keeping `CoreMLSignRecognizer` and `See2Hear/Contracts/` unchanged.
