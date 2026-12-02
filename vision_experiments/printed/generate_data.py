"""Pre-generate the printed-sign training data, then train on it with finetune.py --data.

For each category this writes
    <out>/detector/<category>/NNNNNN.jpg and labels.json   360 x 640 frames and their target boxes
    <out>/reader/<category>.npz                            192 x 96 sign-reader crops and labels
plus <out>/training_sample.jpg. Frames are made exactly as finetune.py makes them on the fly
(rotation, perspective, scale, lighting, color jitter, blur, noise, JPEG), using every CPU core.

From the repository root:

    python vision_experiments/printed/generate_data.py --out data/printed_dataset
    python vision_experiments/printed/finetune.py --data data/printed_dataset
"""

import argparse
import json
import multiprocessing
from pathlib import Path
import random
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import finetune as ft  # noqa: E402

STATE = {}


def init(pdf, labels, photos, backgrounds):
    import cv2
    import torch

    cv2.setNumThreads(1)
    torch.set_num_threads(1)
    STATE["pages"] = ft.load_pages(pdf, labels)
    STATE["photos"] = ft.load_photos(photos)
    STATE["backdrops"] = ft.load_backdrops(backgrounds)


def detector_chunk(job):
    category, folder, start, count, seed = job
    rng = random.Random(seed)
    entries = []
    for index in range(start, start + count):
        image, boxes = ft.detector_sample(rng, category, STATE["pages"], STATE["photos"], STATE["backdrops"])
        name = f"{index:06d}.jpg"
        image.save(Path(folder) / name, quality=95)
        entries.append({"image": name, "boxes": [[round(v, 2) for v in box] for box in boxes]})
    return entries


def reader_chunk(job):
    category, count, seed = job
    return ft.reader_samples(random.Random(seed), category, STATE["pages"], STATE["photos"],
                             STATE["backdrops"], count, headers=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=ft.REPO / "data/printed_dataset")
    parser.add_argument("--pdf", type=Path, default=HERE / "printed_signs.pdf")
    parser.add_argument("--labels", type=Path, default=HERE / "printed_signs.json")
    parser.add_argument("--photos", type=Path)
    parser.add_argument("--backgrounds", type=Path)
    parser.add_argument("--categories", nargs="+", default=list(ft.CATEGORIES), choices=ft.CATEGORIES)
    parser.add_argument("--detector-frames", type=int, default=6000, help="Frames per category")
    parser.add_argument("--reader-samples", type=int, default=1200, help="Sign crops per category")
    parser.add_argument("--workers", type=int, default=ft.cpu_workers() + 1)
    parser.add_argument("--seed", type=int, default=1773)
    args = parser.parse_args()

    pages = ft.load_pages(args.pdf, args.labels)
    photos = ft.load_photos(args.photos)
    backdrops = ft.load_backdrops(args.backgrounds)
    args.out.mkdir(parents=True, exist_ok=True)
    print(f"Writing to {args.out} with {args.workers} processes", flush=True)
    context = multiprocessing.get_context("spawn" if sys.platform == "darwin" else "fork")
    with context.Pool(args.workers, initializer=init,
                      initargs=(args.pdf, args.labels, args.photos, args.backgrounds)) as pool:
        for category in args.categories:
            if not ft.pages_with(pages, category):
                print(f"No {category} signs in the labels; skipping", flush=True)
                continue
            folder = args.out / "detector" / category
            folder.mkdir(parents=True, exist_ok=True)
            started = time.time()
            jobs = [(category, str(folder), start, min(50, args.detector_frames - start), args.seed + start)
                    for start in range(0, args.detector_frames, 50)]
            entries = []
            for part in pool.imap(detector_chunk, jobs):
                entries += part
                print(f"\r{category} detector frames {len(entries)}/{args.detector_frames}", end="", flush=True)
            (folder / "labels.json").write_text(json.dumps(entries))
            print(f" ({time.time() - started:.0f}s)", flush=True)

            pieces = max(1, args.workers)
            jobs = [(category, -(-args.reader_samples // pieces), args.seed + 100_000 + i) for i in range(pieces)]
            results = pool.map(reader_chunk, jobs)
            crops = np.concatenate([r[0] for r in results])
            labels = np.concatenate([r[1] for r in results])
            if category == "gate":
                extra_crops, extra_labels = ft.gate_headers(random.Random(args.seed), args.reader_samples)
                if extra_crops:
                    crops = np.concatenate([crops, np.stack(extra_crops)])
                    labels = np.concatenate([labels, np.array(extra_labels)])
            (args.out / "reader").mkdir(exist_ok=True)
            np.savez_compressed(args.out / "reader" / f"{category}.npz", crops=crops, labels=labels)
            print(f"{category} reader crops {len(labels)}", flush=True)
    ft.save_sample(args.out / "training_sample.jpg", args.categories, pages, photos, backdrops)
    print(f"Done. Preview: {args.out / 'training_sample.jpg'}", flush=True)


if __name__ == "__main__":
    main()
