"""Convert printed-sign ONNX models to the Core ML packages the app bundles.

Use this when training ran with finetune.py --onnx-only on a machine without a working
coremltools (for example a cluster). Run from the repository root on a Mac:

    python vision_experiments/printed/convert_coreml.py

Reads models/onnx/<category>_printed.onnx and <category>_sign_printed.onnx and writes the
matching .mlpackage files to models/coreml/, using the same conversion as the shipped models.
"""

import argparse
import copy
from pathlib import Path
import shutil
import sys
import tempfile

import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import finetune as ft  # noqa: E402
from export import export_models  # noqa: E402  (vision_experiments/detection/export.py)
from readers.export_coreml import export as export_reader  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--models", type=Path, default=HERE / "models")
    args = parser.parse_args()
    source, target = args.models / "onnx", args.models / "coreml"
    target.mkdir(parents=True, exist_ok=True)
    converted = 0
    for category in ft.CATEGORIES:
        detector = source / f"{category}_printed.onnx"
        if detector.exists():
            model = ft.load_detector(detector)
            ft.check_detector(model, detector)
            with tempfile.TemporaryDirectory() as tmp:
                checkpoint = Path(tmp) / f"{category}.pt"
                torch.save({"model": copy.deepcopy(model).float().eval(), "train_args": {}}, checkpoint)
                export_models(checkpoint, Path(tmp) / "out", category)
                ft.publish(Path(tmp) / "out" / f"{category}.mlpackage", target / f"{category}_printed.mlpackage")
            converted += 1
        reader = source / f"{category}_sign_printed.onnx"
        if reader.exists():
            destination = target / f"{reader.stem}.mlpackage"
            if destination.exists():
                shutil.rmtree(destination)
            export_reader(reader, target)
            converted += 1
    print(f"Converted {converted} models into {target}", flush=True)


if __name__ == "__main__":
    main()
