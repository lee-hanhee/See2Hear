# Printed-sign fine-tuning

`finetune.py` fine-tunes the shipped gate, restaurant and washroom detectors and sign
readers on the printed signs in `printed_signs.pdf` (labels in `printed_signs.json`).
It starts from the current models in `detection/models/` and `readers/models/`, never
modifies them, and writes a separate set with a `_printed` suffix to `models/coreml/`
and `models/onnx/`. The app's Real mode is meant to use that set; Test mode keeps the
originals. Training frames are generated on the fly (rotation, perspective, scale,
lighting, color jitter, blur, noise, JPEG); a few examples are saved to
`data/.printed_training/preview/`.

From the repository root:

```sh
python3 -m venv .venv-printed
.venv-printed/bin/pip install -r vision_experiments/printed/requirements.txt
.venv-printed/bin/python vision_experiments/printed/finetune.py
```

To generate the data once (in parallel on all CPU cores) and then train from it, which keeps
a GPU busy instead of waiting on frame generation:

```sh
.venv-printed/bin/python vision_experiments/printed/generate_data.py --out data/printed_dataset
.venv-printed/bin/python vision_experiments/printed/finetune.py --data data/printed_dataset
```

`generate_data.py` writes 360 x 640 detector frames with `labels.json` boxes and `.npz` reader
crops per category, plus `training_sample.jpg`. Defaults: 6000 frames and 1200 crops per category.

The device defaults to CUDA, then Apple MPS, then CPU. Useful flags: `--categories gate`,
`--detector-epochs`, `--reader-epochs`, `--skip-export`, `--photos photos.json`
(labeled phone photos of the printouts), `--backgrounds DIR` (sign-free photos to place
pages on).
