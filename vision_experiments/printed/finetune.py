"""Fine-tune the shipped sign detectors and sign readers on printed copies of airport signs.

The results are a separate model set for the app's Real (live camera) mode. Test
mode and the Python evaluation keep using the original models, which this script
never modifies. Training starts from the current shipped weights (not from the base
YOLO11n or ImageNet weights) and is meant to fit the printed signs closely.

The repository keeps only the exported ONNX and Core ML models, so the starting
weights are rebuilt from the checked-in ONNX files and checked against them before
training. Training images are synthesized from the pages of a PDF: each page is
placed like a sheet of paper in a 1080 x 1920 portrait frame with random rotation,
perspective, scale, lighting, color, blur, noise and JPEG artifacts. Optional
labeled phone photos of the printouts can be mixed in with --photos.

Outputs keep the shipped formats and tensor shapes, with a "_printed" suffix:
models/coreml/<category>_printed.mlpackage and <category>_sign_printed.mlpackage
(bundled into the app), and the matching .onnx files in models/onnx/. The
distance networks are not retrained: a sheet of paper at arm's length says nothing
about how far away a real airport sign is, so Real mode keeps the original ones.

Run from the repository root (see vision_experiments/printed/README.md):

    python vision_experiments/printed/finetune.py
"""

import argparse
from collections import Counter
import copy
import io
import json
import math
import os
from pathlib import Path
import random
import shutil
import sys

import cv2
import numpy as np
import onnx
from onnx import numpy_helper
import onnxruntime as ort
from PIL import Image, ImageEnhance, ImageFilter
import torch
from torch import nn

HERE = Path(__file__).resolve().parent
VISION = HERE.parent
REPO = VISION.parent
sys.path.insert(0, str(VISION))
sys.path.insert(0, str(VISION / "detection"))

from readers.networks import CropReader  # noqa: E402
from readers.preprocess import ARROWS, GATES, CROP_SIZE, sign_pixels  # noqa: E402

CATEGORIES = ("gate", "restaurant", "washroom")
# The printed gate reader adds two direction-board rows to the shipped classes (unreadable, gates 1-6).
# The app maps 7 to gates 1-2 pointing right and 8 to gates 3-6 pointing left (CoreMLSignRecognizer).
GATE_DIRECTIONS = ("1-2", "3-6")
GATE_CLASSES = 7 + len(GATE_DIRECTIONS)
FRAME = (1080, 1920)  # upright portrait capture size used by the app
CANVAS = 640
DETECTOR_SCALE = CANVAS / FRAME[1]  # detector frames are rendered at 360 x 640
PAPER = (246, 246, 242)


# ---------------------------------------------------------------- pages and labels


def load_pages(pdf, labels):
    """Render each page upright and return its image and its signs in page pixels."""
    import pypdfium2

    spec = json.loads(Path(labels).read_text())
    document = pypdfium2.PdfDocument(str(pdf))
    pages = []
    for entry in spec["pages"]:
        image = document[entry["page"] - 1].render(scale=150 / 72).to_pil().convert("RGB")
        image = image.rotate(entry.get("rotate", 0), expand=True, fillcolor=PAPER)
        w, h = image.size

        def pixels(box):
            return [box[0] * w, box[1] * h, box[2] * w, box[3] * h]

        # Hide partial signs that should count as neither a positive nor a negative.
        for ignored in entry.get("ignore", []):
            x1, y1, x2, y2 = (round(v) for v in pixels(ignored["box"]))
            image.paste(PAPER, (x1, y1, x2, y2))
        signs = [dict(sign, box=pixels(sign["box"])) for sign in entry["signs"]]
        pages.append({"page": entry["page"], "image": image, "signs": signs})
    return pages


def load_photos(path):
    """Optional real photos: [{"image": path, "signs": [{"category", "box": px, "gate"|"arrow"}]}]."""
    if not path:
        return []
    root = Path(path).parent
    photos = []
    for entry in json.loads(Path(path).read_text()):
        image = Image.open(root / entry["image"]).convert("RGB")
        photos.append({"image": image, "signs": entry["signs"]})
    return photos


# ---------------------------------------------------------------- synthetic frames


def background(rng, size):
    """A plausible indoor backdrop: smooth gradient, a few soft shapes and sensor noise."""
    w, h = size
    top = np.array([rng.randint(40, 235) for _ in range(3)], np.float32)
    bottom = np.clip(top + np.array([rng.randint(-70, 70) for _ in range(3)]), 0, 255)
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    img = (top * (1 - t) + bottom * t).repeat(w, axis=1)
    for _ in range(rng.randint(0, 6)):
        color = [rng.randint(0, 255) for _ in range(3)]
        x, y = rng.randrange(w), rng.randrange(h)
        bw, bh = rng.randint(w // 10, w // 2), rng.randint(h // 12, h // 3)
        cv2.rectangle(img, (x, y), (x + bw, y + bh), color, -1)
    img = cv2.GaussianBlur(img, (0, 0), rng.uniform(2, 12))
    img += np.random.default_rng(rng.randrange(2**32)).normal(0, rng.uniform(1, 6), img.shape)
    return np.clip(img, 0, 255).astype(np.uint8)


def place(rng, page, frame_size, backdrops):
    """Paste one printed page into a frame. Returns the frame and the signs in frame pixels."""
    fw, fh = frame_size
    canvas = (
        np.asarray(rng.choice(backdrops).resize(frame_size)).copy()
        if backdrops and rng.random() < 0.7
        else background(rng, frame_size)
    )
    src = np.asarray(page["image"])
    ph, pw = src.shape[:2]
    # Sheet width between a third of the frame and slightly wider than it.
    target_w = fw * rng.uniform(0.35, 1.1)
    scale = target_w / pw
    corners = np.array([[0, 0], [pw, 0], [pw, ph], [0, ph]], np.float32) * scale
    # Mostly in-plane rotation, plus mild perspective from holding the page at an angle.
    angle = math.radians(rng.gauss(0, 9) if rng.random() < 0.85 else rng.uniform(-30, 30))
    jitter = 0.08 * target_w
    corners += np.array([[rng.uniform(-jitter, jitter), rng.uniform(-jitter, jitter)] for _ in range(4)], np.float32)
    center = corners.mean(axis=0)
    rot = np.array([[math.cos(angle), -math.sin(angle)], [math.sin(angle), math.cos(angle)]], np.float32)
    corners = (corners - center) @ rot.T
    span = corners.max(axis=0) - corners.min(axis=0)
    cx = rng.uniform(min(span[0] / 2, fw / 2), max(fw - span[0] / 2, fw / 2))
    cy = rng.uniform(min(span[1] / 2, fh / 2), max(fh - span[1] / 2, fh / 2))
    corners += np.array([cx, cy], np.float32)
    source = np.array([[0, 0], [pw, 0], [pw, ph], [0, ph]], np.float32)
    homography = cv2.getPerspectiveTransform(source, corners)

    # Paper lighting: a soft gradient across the sheet and an overall exposure change.
    shade = np.linspace(rng.uniform(0.75, 1.05), rng.uniform(0.75, 1.05), pw, dtype=np.float32)
    lit = np.clip(src.astype(np.float32) * shade[None, :, None] * rng.uniform(0.8, 1.15), 0, 255).astype(np.uint8)
    warped = cv2.warpPerspective(lit, homography, frame_size, flags=cv2.INTER_LINEAR)
    mask = cv2.warpPerspective(np.full((ph, pw), 255, np.uint8), homography, frame_size)
    mask = cv2.GaussianBlur(mask, (3, 3), 0)[..., None] / 255.0
    frame = (canvas * (1 - mask) + warped * mask).astype(np.uint8)

    signs = []
    for sign in page["signs"]:
        x1, y1, x2, y2 = sign["box"]
        pts = cv2.perspectiveTransform(np.array([[[x1, y1], [x2, y1], [x2, y2], [x1, y2]]], np.float32), homography)[0]
        bx1, by1 = pts.min(axis=0)
        bx2, by2 = pts.max(axis=0)
        full = (bx2 - bx1) * (by2 - by1)
        cx1, cy1, cx2, cy2 = max(bx1, 0), max(by1, 0), min(bx2, fw), min(by2, fh)
        if cx2 <= cx1 or cy2 <= cy1:
            continue
        visible = (cx2 - cx1) * (cy2 - cy1) / full
        signs.append(dict(sign, box=[float(cx1), float(cy1), float(cx2), float(cy2)], visible=visible))
    return frame, signs


def camera_effects(rng, frame):
    """Color jitter, blur, noise and compression, applied to the whole frame."""
    image = Image.fromarray(frame)
    image = ImageEnhance.Brightness(image).enhance(rng.uniform(0.75, 1.25))
    image = ImageEnhance.Contrast(image).enhance(rng.uniform(0.75, 1.25))
    image = ImageEnhance.Color(image).enhance(rng.uniform(0.7, 1.3))
    if rng.random() < 0.5:
        image = image.filter(ImageFilter.GaussianBlur(rng.uniform(0.3, 1.6)))
    arr = np.asarray(image).astype(np.float32)
    arr += np.random.default_rng(rng.randrange(2**32)).normal(0, rng.uniform(0, 7), arr.shape)
    image = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=rng.randint(55, 95))
    return Image.open(buffer).convert("RGB")


def synthetic_frame(rng, pages, frame_size, backdrops, page=None):
    """One frame holding one page (or none), with the signs it shows."""
    if page is None:
        frame = background(rng, frame_size) if not backdrops or rng.random() < 0.4 else np.asarray(
            rng.choice(backdrops).resize(frame_size)
        )
        return camera_effects(rng, frame), []
    frame, signs = place(rng, page, frame_size, backdrops)
    return camera_effects(rng, frame), signs


DISTRACTOR_TEXT = (
    "EXIT", "Sortie", "Baggage Claim", "Information", "Taxi", "Security", "Check-in", "Arrivals", "Departures",
    "Parking", "Elevator", "Stairs", "Pharmacy", "Duty Free", "Lounge", "Customs", "Lost & Found", "Car Rental",
    "Ground Transportation", "Prayer Room", "Nursery", "Shops", "Currency Exchange", "Bus", "Train",
)


def distractor_sheet(rng):
    """A printed page of sign-like panels that are none of the targets: negatives for every detector,
    and 'none' crops for the readers. Their boxes are labeled category "other"."""
    from PIL import ImageDraw, ImageFont

    w, h = (1650, 1275) if rng.random() < 0.6 else (1275, 1650)
    page = Image.new("RGB", (w, h), PAPER)
    draw = ImageDraw.Draw(page)
    signs = []
    colors = [(30, 30, 32), (20, 60, 140), (0, 110, 60), (240, 200, 0), (170, 20, 20), (70, 70, 70), (250, 250, 250)]
    for _ in range(rng.randint(1, 3)):
        pw, ph = rng.randint(w // 3, w - 80), rng.randint(h // 9, h // 3)
        x, y = rng.randint(30, w - pw - 30), rng.randint(30, h - ph - 30)
        color = rng.choice(colors)
        ink = (20, 20, 20) if sum(color) > 450 else (245, 245, 245)
        draw.rectangle((x, y, x + pw, y + ph), fill=color, outline=(90, 90, 90), width=3)
        size = max(14, int(ph * rng.uniform(0.3, 0.55)))
        try:
            font = ImageFont.load_default(size=size)
        except TypeError:  # Pillow < 10.1
            font = ImageFont.load_default()
        draw.text((x + ph * 0.25, y + ph / 2), rng.choice(DISTRACTOR_TEXT), font=font, fill=ink, anchor="lm")
        if rng.random() < 0.6:
            # A round badge with an arrow, like the real direction signs.
            r, cx, cy = ph * 0.33, x + pw - ph * 0.55, y + ph / 2
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ink)
            angle = rng.choice((0, math.pi / 2, math.pi, -math.pi / 2, -math.pi / 4))
            tip = (cx + 0.7 * r * math.cos(angle), cy - 0.7 * r * math.sin(angle))
            left = (cx + 0.5 * r * math.cos(angle + 2.4), cy - 0.5 * r * math.sin(angle + 2.4))
            right = (cx + 0.5 * r * math.cos(angle - 2.4), cy - 0.5 * r * math.sin(angle - 2.4))
            draw.polygon([tip, left, right], fill=color)
        signs.append({"category": "other", "box": [x, y, x + pw, y + ph]})
    return {"page": 0, "image": page, "signs": signs}


def pages_with(pages, category):
    return [p for p in pages if any(s["category"] == category for s in p["signs"])]


# ---------------------------------------------------------------- detector


def letterbox_tensor(image):
    """Same 640-square centered letterbox (pad 114) as detection/inference.py and the app."""
    scale = min(CANVAS / image.width, CANVAS / image.height)
    w, h = max(1, round(image.width * scale)), max(1, round(image.height * scale))
    left, top = (CANVAS - w) // 2, (CANVAS - h) // 2
    canvas = Image.new("RGB", (CANVAS, CANVAS), (114, 114, 114))
    canvas.paste(image.resize((w, h), Image.Resampling.BILINEAR), (left, top))
    tensor = torch.from_numpy(np.asarray(canvas).copy()).permute(2, 0, 1).float() / 255
    return tensor, (left, top, scale)


def detector_sample(rng, category, pages, photos, backdrops):
    """One detector training frame (360 x 640, the app's frame at detector scale) and its target boxes."""
    positives = pages_with(pages, category)
    others = [p for p in pages if p not in positives]
    roll = rng.random()
    if photos and roll < 0.25:
        photo = rng.choice(photos)
        image, signs = camera_effects(rng, np.asarray(photo["image"])), photo["signs"]
    elif roll < 0.6:
        image, signs = synthetic_frame(rng, pages, (360, 640), backdrops, rng.choice(positives))
    elif roll < 0.72 and others:
        image, signs = synthetic_frame(rng, pages, (360, 640), backdrops, rng.choice(others))
    elif roll < 0.9:
        # Sign-like panels that are none of the targets: the detector must not box them.
        image, signs = synthetic_frame(rng, pages, (360, 640), backdrops, distractor_sheet(rng))
    else:
        image, signs = synthetic_frame(rng, pages, (360, 640), backdrops)
    boxes = [s["box"] for s in signs if s["category"] == category and s.get("visible", 1) >= 0.6]
    return image, boxes


def to_batch(samples):
    """Letterbox (image, boxes) pairs into a YOLO batch: images and normalized xywh targets."""
    images, targets = [], []
    for index, (image, boxes) in enumerate(samples):
        tensor, (left, top, scale) = letterbox_tensor(image)
        images.append(tensor)
        for box in boxes:
            x1, y1, x2, y2 = (v * scale for v in box)
            x1, x2, y1, y2 = x1 + left, x2 + left, y1 + top, y2 + top
            targets.append([index, (x1 + x2) / 2 / CANVAS, (y1 + y2) / 2 / CANVAS, (x2 - x1) / CANVAS, (y2 - y1) / CANVAS])
    targets = torch.tensor(targets, dtype=torch.float32).reshape(-1, 5)
    batch = {"batch_idx": targets[:, 0], "cls": torch.zeros(len(targets), 1), "bboxes": targets[:, 1:]}
    return torch.stack(images), batch


def detector_batch(rng, size, category, pages, photos, backdrops):
    return to_batch([detector_sample(rng, category, pages, photos, backdrops) for _ in range(size)])


def saved_detector_batches(data, category, size, seed):
    """Endless batches drawn at random from frames written by generate_data.py."""
    root = Path(data) / "detector" / category
    entries = json.loads((root / "labels.json").read_text())
    rng = random.Random(seed)
    while True:
        picks = [rng.choice(entries) for _ in range(size)]
        yield to_batch([(Image.open(root / e["image"]).convert("RGB"), e["boxes"]) for e in picks])


class DetectorBatches(torch.utils.data.IterableDataset):
    """Endless detector batches, generated in parallel worker processes (frame synthesis is the bottleneck)."""

    def __init__(self, seed, size, category, pages, photos, backdrops):
        super().__init__()
        self.seed, self.size, self.category = seed, size, category
        self.pages, self.photos, self.backdrops = pages, photos, backdrops

    def __iter__(self):
        info = torch.utils.data.get_worker_info()
        cv2.setNumThreads(1)
        torch.set_num_threads(1)
        rng = random.Random(self.seed + 7919 * (info.id + 1 if info else 0))
        while True:
            yield detector_batch(rng, self.size, self.category, self.pages, self.photos, self.backdrops)


def cpu_workers():
    try:
        available = len(os.sched_getaffinity(0))  # respects SLURM CPU limits
    except AttributeError:
        available = os.cpu_count() or 2
    return max(1, min(16, available - 1))


def load_detector(path):
    """Rebuild a trainable YOLO11n with the shipped weights. The ONNX keeps fused conv names."""
    from ultralytics.nn.tasks import DetectionModel

    model = DetectionModel("yolo11n.yaml", nc=1, verbose=False).fuse(verbose=False)
    weights = {t.name: torch.from_numpy(numpy_helper.to_array(t).copy()) for t in onnx.load(str(path)).graph.initializer}
    state = model.state_dict()
    loaded = {k: v for k, v in weights.items() if k in state}
    missing = [k for k, v in state.items() if k not in loaded and v.dtype.is_floating_point and "dfl" not in k]
    if missing or any(loaded[k].shape != state[k].shape for k in loaded):
        raise ValueError(f"{path.name}: ONNX weights do not match YOLO11n ({missing[:5]})")
    model.load_state_dict(loaded, strict=False)
    return model


def quiet_onnxruntime():
    """Explicit thread counts, so onnxruntime does not try to pin threads to cores a SLURM job lacks."""
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    options.inter_op_num_threads = 1
    return options


def detector_output(model, tensor):
    head = model.model[-1]
    head.export, head.format = True, "onnx"
    try:
        with torch.no_grad():
            return model.eval()(tensor)
    finally:
        head.export = False


def export_detector_onnx(model, path):
    """The ONNX half of detection/export.py, without coremltools (for machines that lack it)."""
    model = copy.deepcopy(model).cpu().float().eval()
    head = model.model[-1]
    head.export, head.dynamic, head.format = True, False, "onnx"
    dummy = torch.rand((1, 3, CANVAS, CANVAS), generator=torch.Generator().manual_seed(42))
    path.parent.mkdir(parents=True, exist_ok=True)
    with torch.no_grad():
        reference = model(dummy).numpy()
        torch.onnx.export(model, dummy, str(path), dynamo=False, opset_version=17,
                          input_names=["image"], output_names=["detections"])
    session = ort.InferenceSession(str(path), quiet_onnxruntime(), providers=["CPUExecutionProvider"])
    np.testing.assert_allclose(session.run(["detections"], {"image": dummy.numpy()})[0], reference, atol=3e-3, rtol=2e-4)
    print(f"Saved {path} (convert to Core ML with convert_coreml.py)", flush=True)


def check_detector(model, path):
    dummy = torch.rand((1, 3, CANVAS, CANVAS), generator=torch.Generator().manual_seed(7))
    session = ort.InferenceSession(str(path), quiet_onnxruntime(), providers=["CPUExecutionProvider"])
    reference = session.run(["detections"], {"image": dummy.numpy()})[0]
    ours = detector_output(model, dummy).numpy()
    error = float(np.abs(ours - reference).max())
    if error > 2e-2:
        raise ValueError(f"Rebuilt {path.name} disagrees with the ONNX model (max error {error:.4f})")
    print(f"Rebuilt {path.name} from ONNX (max difference {error:.1e})", flush=True)


def detector_validation(rng, category, pages, backdrops, frames=60):
    """A fixed set of held-out synthetic full-resolution frames with their true boxes."""
    samples = []
    for _ in range(frames):
        image, signs = synthetic_frame(rng, pages, FRAME, backdrops, rng.choice(pages_with(pages, category)))
        truth = [s["box"] for s in signs if s["category"] == category and s.get("visible", 1) >= 0.6]
        if truth:
            samples.append((letterbox_tensor(image), image.size, truth))
    return samples


def detector_recall(model, samples, device):
    """Share of validation frames where the top box overlaps a true sign (IoU >= 0.5)."""
    from inference import decode

    hits = 0
    model = model.to(device)
    for (tensor, (left, top, scale)), size, truth in samples:
        output = detector_output(model, tensor[None].to(device)).cpu().numpy()
        found = decode(output, size, (left, top, scale, scale))
        if found and max(iou(found[0][0], t) for t in truth) >= 0.5:
            hits += 1
    return hits / max(len(samples), 1)


def iou(a, b):
    w = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    h = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = w * h
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def train_detector(category, args, pages, photos, backdrops):
    from ultralytics.cfg import get_cfg
    from ultralytics.utils.loss import v8DetectionLoss

    path = starting_model(args, f"{category}_printed.onnx", VISION / "detection/models" / f"{category}.onnx")
    model = load_detector(path)
    check_detector(model, path)
    device = torch.device(args.device)
    validation = detector_validation(random.Random(99), category, pages, backdrops)
    before = detector_recall(model, validation, device)
    model.to(device)
    model.args = get_cfg()
    criterion = v8DetectionLoss(model)
    # Everything trains by default: the printed set is small and the goal is to fit it closely.
    for layer in model.model[: args.frozen_layers]:
        layer.requires_grad_(False)
    params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(params, lr=args.detector_lr, weight_decay=5e-4)
    steps = args.detector_epochs * args.steps_per_epoch
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, steps, eta_min=args.detector_lr * 0.05)
    if args.data:
        batches = saved_detector_batches(args.data, category, args.batch, args.seed)
        print(f"{category} detector: training on pre-generated frames in {args.data}", flush=True)
    else:
        workers = args.workers if args.workers is not None else cpu_workers()
        loader = torch.utils.data.DataLoader(
            DetectorBatches(args.seed, args.batch, category, pages, photos, backdrops),
            batch_size=None,
            num_workers=workers,
            prefetch_factor=4 if workers else None,
            persistent_workers=bool(workers),
        )
        batches = iter(loader)
        print(f"{category} detector: generating frames with {workers} worker processes", flush=True)
    for epoch in range(args.detector_epochs):
        model.train()
        running = 0.0
        for _ in range(args.steps_per_epoch):
            images, batch = next(batches)
            batch = {k: v.to(device) for k, v in batch.items()}
            loss, _ = criterion(model(images.to(device)), batch)
            loss = loss.sum()
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(params, 10.0)
            optimizer.step()
            scheduler.step()
            running += loss.item()
        recall = detector_recall(model, validation, device)
        print(f"{category} detector epoch {epoch + 1}/{args.detector_epochs} loss {running / args.steps_per_epoch:.3f} "
              f"validation recall {recall:.0%}", flush=True)
        if args.save_every and (epoch + 1) % args.save_every == 0:
            path = args.work / "checkpoints" / f"{category}_detector_epoch{epoch + 1:03d}.pt"
            path.parent.mkdir(parents=True, exist_ok=True)
            torch.save({"model": copy.deepcopy(model).cpu().float().eval(), "train_args": {}}, path)
            print(f"Saved {path}", flush=True)
    after = detector_recall(model, validation, device)
    print(f"{category} detector: printed-sign recall {before:.0%} before, {after:.0%} after", flush=True)
    checkpoint = args.work / f"{category}_detector.pt"
    torch.save({"model": copy.deepcopy(model).cpu().float().eval(), "train_args": {}}, checkpoint)
    if args.onnx_only:
        export_detector_onnx(model, args.output / "onnx" / f"{category}_printed.onnx")
    elif not args.skip_export:
        from export import export_models

        # export_models names files after the category; rename them to the printed variant.
        staging = args.work / "export"
        export_models(checkpoint, staging, category)
        publish(staging / f"{category}.onnx", args.output / "onnx" / f"{category}_printed.onnx")
        publish(staging / f"{category}.mlpackage", args.output / "coreml" / f"{category}_printed.mlpackage")


# ---------------------------------------------------------------- sign readers


def starting_model(args, printed_name, shipped):
    """With --resume, start from the last fine-tuned model when there is one; otherwise from the shipped one."""
    printed = args.output / "onnx" / printed_name
    path = printed if args.resume and printed.exists() else shipped
    print(f"Starting from {path.relative_to(REPO) if path.is_relative_to(REPO) else path}", flush=True)
    return path


def load_reader(path):
    """Rebuild a CropReader from its ONNX graph. Batch norms were folded into the convolutions,
    so each one becomes an identity that stays in eval mode while the folded weights train."""
    graph = onnx.load(str(path)).graph
    constants = {t.name: numpy_helper.to_array(t) for t in graph.initializer}
    aliases = {n.output[0]: n.input[0] for n in graph.node if n.op_type == "Identity" and n.input[0] in constants}

    def value(name):
        return torch.from_numpy(constants[aliases.get(name, name)].copy())

    gemm = next(n for n in graph.node if n.op_type in ("Gemm", "MatMul"))
    readout_shape = constants[aliases.get(gemm.input[1], gemm.input[1])].shape
    classes = readout_shape[0] if readout_shape[1] == 576 * 3 else readout_shape[1]
    model = CropReader(classes, pretrained=False)
    convs = [n for n in graph.node if n.op_type == "Conv"]
    modules = [(name, m) for name, m in model.named_modules() if isinstance(m, nn.Conv2d)]
    if len(convs) != len(modules):
        raise ValueError(f"{path.name}: {len(convs)} ONNX convolutions for {len(modules)} reader convolutions")
    for node, (name, conv) in zip(convs, modules):
        weight = value(node.input[1])
        bias = value(node.input[2]) if len(node.input) > 2 else torch.zeros(conv.out_channels)
        if weight.shape != conv.weight.shape:
            raise ValueError(f"{path.name}: shape mismatch at {name}")
        conv.weight.data.copy_(weight)
        parent_name, index = name.rsplit(".", 1)
        parent = model.get_submodule(parent_name)
        follower = parent[int(index) + 1] if index.isdigit() and int(index) + 1 < len(parent) else None
        if isinstance(follower, nn.BatchNorm2d):
            follower.weight.data.fill_(1)
            follower.bias.data.copy_(bias)
            follower.running_mean.zero_()
            follower.running_var.fill_(1 - follower.eps)
        else:
            conv.bias.data.copy_(bias)
    linear = model.readout[-1]
    weight = value(gemm.input[1])
    linear.weight.data.copy_(weight if weight.shape == linear.weight.shape else weight.T)
    add = gemm if gemm.op_type == "Gemm" else next(n for n in graph.node if n.op_type == "Add" and gemm.output[0] in n.input)
    bias_name = add.input[2] if add.op_type == "Gemm" else next(i for i in add.input if i != gemm.output[0])
    linear.bias.data.copy_(value(bias_name))
    return model


def widen_readout(model, classes):
    """Add output classes to a reader, keeping the shipped weights for the existing ones."""
    old = model.readout[-1]
    new = nn.Linear(old.in_features, classes)
    with torch.no_grad():
        new.weight.normal_(0, 0.01)
        new.bias.fill_(float(old.bias.min()))
        new.weight[: old.out_features] = old.weight
        new.bias[: old.out_features] = old.bias
    model.readout[-1] = new


def freeze_norms(model):
    for module in model.modules():
        if isinstance(module, nn.BatchNorm2d):
            module.eval()


def check_reader(model, path):
    example = torch.rand((4, 3, CROP_SIZE[1], CROP_SIZE[0]), generator=torch.Generator().manual_seed(7))
    session = ort.InferenceSession(str(path), quiet_onnxruntime(), providers=["CPUExecutionProvider"])
    reference = np.concatenate([session.run(None, {"crop": x[None].numpy()})[0] for x in example])
    with torch.no_grad():
        ours = model.eval()(example).numpy()
    error = float(np.abs(ours - reference).max())
    if error > 1e-3:
        raise ValueError(f"Rebuilt {path.name} disagrees with the ONNX model (max error {error:.4f})")
    print(f"Rebuilt {path.name} from ONNX (max difference {error:.1e})", flush=True)


def reader_label(sign, category):
    if category == "gate":
        if sign.get("gates"):
            return 7 + GATE_DIRECTIONS.index(sign["gates"])
        return GATES.index(sign.get("gate"))
    return ARROWS.index(sign.get("arrow"))


def jittered(rng, box, amount, size):
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1
    out = [x1 + rng.uniform(-amount, amount) * w, y1 + rng.uniform(-amount, amount) * h,
           x2 + rng.uniform(-amount, amount) * w, y2 + rng.uniform(-amount, amount) * h]
    return [max(0, out[0]), max(0, out[1]), min(size[0], out[2]), min(size[1], out[3])]


def gate_headers(rng, count):
    """Synthetic gate headers for every digit, including gates 5 and 6, which are not on the printouts."""
    from readers.train import synthetic_gate

    crops, labels = [], []
    try:
        for gate in range(1, 7):
            for _ in range(max(10, count // 30)):
                crops.append(synthetic_gate(rng, str(gate)))
                labels.append(gate)
    except OSError:
        print("DejaVuSans.ttf not found; skipping synthetic gate headers", flush=True)
        return [], []
    return crops, labels


def reader_samples(rng, category, pages, photos, backdrops, count, headers=True):
    """Crops of printed signs exactly as the app crops them, plus 'unreadable' negatives."""
    crops, labels = [], []
    positives = pages_with(pages, category)
    others = [p for p in pages if p not in positives]
    while len(labels) < count:
        roll = rng.random()
        if photos and roll < 0.2:
            photo = rng.choice(photos)
            image, signs = camera_effects(rng, np.asarray(photo["image"])), photo["signs"]
        else:
            image, signs = synthetic_frame(rng, pages, FRAME, backdrops, rng.choice(positives))
        for sign in signs:
            if sign["category"] == category and sign.get("visible", 1) >= 0.8:
                box = jittered(rng, sign["box"], rng.choice((0, 0.04, 0.08, 0.12)), image.size)
                crops.append(sign_pixels(image, box, category))
                labels.append(reader_label(sign, category))
        if rng.random() < 0.3:
            # Something the detector might wrongly box: another sign, a sign-like distractor, or background.
            choice = rng.random()
            negative = distractor_sheet(rng) if choice < 0.5 else rng.choice(others) if others and choice < 0.85 else None
            image, signs = synthetic_frame(rng, pages, FRAME, backdrops, negative)
            w, h = image.size
            box = rng.choice([s["box"] for s in signs]) if signs and rng.random() < 0.6 else None
            if box is None:
                bw, bh = rng.randint(80, w // 2), rng.randint(60, h // 4)
                x, y = rng.randrange(w - bw), rng.randrange(h - bh)
                box = [x, y, x + bw, y + bh]
            crops.append(sign_pixels(image, box, category))
            labels.append(0)
    if headers and category == "gate":
        extra_crops, extra_labels = gate_headers(rng, count)
        crops += extra_crops
        labels += extra_labels
    return np.stack(crops), np.array(labels)


def reader_accuracy(model, crops, labels, device):
    with torch.no_grad():
        model = model.to(device).eval()
        x = torch.from_numpy(crops).float().to(device) / 255
        predictions = torch.cat([model(chunk) for chunk in x.split(64)]).argmax(1).cpu().numpy()
    return float((predictions == labels).mean())


def train_reader(category, args, pages, photos, backdrops):
    path = starting_model(args, f"{category}_sign_printed.onnx", VISION / "readers/models" / f"{category}_sign.onnx")
    model = load_reader(path)
    check_reader(model, path)
    if category == "gate" and model.readout[-1].out_features < GATE_CLASSES:
        widen_readout(model, GATE_CLASSES)
    device = torch.device(args.device)
    rng = random.Random(args.seed + 1)
    if args.data:
        saved = np.load(Path(args.data) / "reader" / f"{category}.npz")
        crops, labels = saved["crops"], saved["labels"]
    else:
        crops, labels = reader_samples(rng, category, pages, photos, backdrops, args.reader_samples)
    held_crops, held_labels = reader_samples(random.Random(98), category, pages, photos, backdrops, 200)
    print(f"{category} reader label counts {dict(sorted(Counter(labels.tolist()).items()))}", flush=True)
    before = reader_accuracy(model, held_crops, held_labels, device)
    for block in model.features[: args.frozen_blocks]:
        block.requires_grad_(False)
    optimizer = torch.optim.AdamW(
        [
            {"params": [p for p in model.features.parameters() if p.requires_grad], "lr": args.reader_lr},
            {"params": model.readout.parameters(), "lr": args.reader_lr * 3},
        ],
        weight_decay=0.004,
    )
    loss_fn = nn.CrossEntropyLoss(label_smoothing=0.015)
    data = torch.from_numpy(crops)
    targets = torch.from_numpy(labels).long()
    for epoch in range(args.reader_epochs):
        model.train()
        freeze_norms(model)
        order = torch.randperm(len(targets))
        correct = 0
        for start in range(0, len(order), 32):
            index = order[start : start + 32]
            x = data[index].float().to(device) / 255
            y = targets[index].to(device)
            gain = torch.rand(len(y), 1, 1, 1, device=device) * 0.42 + 0.79
            x = (x * gain + torch.rand(len(y), 1, 1, 1, device=device) * 0.12 - 0.06).clamp(0, 1)
            if category != "gate":
                # Mirror the crop and swap left and right, as the original training does.
                flip = torch.rand(len(y), device=device) < 0.45
                x[flip] = x[flip].flip(-1)
                y = torch.where(flip & ((y == 1) | (y == 2)), 3 - y, y)
            logits = model(x)
            loss = loss_fn(logits, y)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
            correct += (logits.argmax(1) == y).sum().item()
        accuracy = reader_accuracy(model, held_crops, held_labels, device)
        print(f"{category} reader epoch {epoch + 1}/{args.reader_epochs} training accuracy {correct / len(targets):.3f} "
              f"validation accuracy {accuracy:.0%}", flush=True)
        if args.save_every and (epoch + 1) % args.save_every == 0:
            path = args.work / "checkpoints" / f"{category}_sign_epoch{epoch + 1:03d}.pt"
            path.parent.mkdir(parents=True, exist_ok=True)
            torch.save(copy.deepcopy(model).cpu().state_dict(), path)
            print(f"Saved {path}", flush=True)
    after = reader_accuracy(model, held_crops, held_labels, device)
    print(f"{category} reader: printed-sign accuracy {before:.0%} before, {after:.0%} after", flush=True)
    model = model.eval().cpu()
    if not args.skip_export:
        from readers.train import export as export_onnx

        if not args.onnx_only:
            from readers.export_coreml import export as export_coreml

        example = (torch.from_numpy(crops[:1]).float() / 255,)
        onnx_path = args.output / "onnx" / f"{category}_sign_printed"
        export_onnx(model, example, ("crop",), onnx_path)
        if not args.onnx_only:
            (args.output / "coreml").mkdir(parents=True, exist_ok=True)
            export_coreml(onnx_path.with_suffix(".onnx"), args.output / "coreml")


# ---------------------------------------------------------------- main


def save_sample(path, categories, pages, photos, backdrops):
    """One JPEG per run: for each category, four detector inputs (640 letterbox, target boxes in
    green) and four sign-reader crops with their labels, exactly as training generates them."""
    from PIL import ImageDraw

    rng = random.Random(5)
    rows = []
    for category in categories:
        if not pages_with(pages, category):
            continue
        images, batch = detector_batch(rng, 4, category, pages, photos, backdrops)
        boxes = torch.cat([batch["batch_idx"][:, None], batch["bboxes"]], 1).tolist()
        row = Image.new("RGB", (4 * 320, 320 + 160), (30, 30, 30))
        for i, tensor in enumerate(images):
            tile = Image.fromarray((tensor.permute(1, 2, 0).numpy() * 255).astype(np.uint8))
            draw = ImageDraw.Draw(tile)
            for index, cx, cy, w, h in boxes:
                if int(index) == i:
                    draw.rectangle([(cx - w / 2) * CANVAS, (cy - h / 2) * CANVAS, (cx + w / 2) * CANVAS,
                                    (cy + h / 2) * CANVAS], outline=(0, 255, 0), width=4)
            draw.text((10, 10), f"{category} detector", fill=(255, 255, 0))
            row.paste(tile.resize((320, 320)), (i * 320, 0))
        crops, labels = reader_samples(rng, category, pages, photos, backdrops, 4)
        names = GATES + tuple(f"gates {g}" for g in GATE_DIRECTIONS) if category == "gate" else ARROWS
        for i, (crop, label) in enumerate(zip(crops[:4], labels[:4])):
            tile = Image.fromarray(np.ascontiguousarray(crop.transpose(1, 2, 0))).resize((300, 150))
            ImageDraw.Draw(tile).text((6, 4), f"reader: {names[label] or 'none'}", fill=(255, 255, 0))
            row.paste(tile, (i * 320 + 10, 325))
        rows.append(row)
    sheet = Image.new("RGB", (4 * 320, sum(r.height for r in rows)), (30, 30, 30))
    for i, row in enumerate(rows):
        sheet.paste(row, (0, i * row.height))
    sheet.save(path, quality=90)



def load_backdrops(folder):
    if not folder:
        return []
    return [Image.open(p).convert("RGB") for p in sorted(Path(folder).iterdir())
            if p.suffix.lower() in (".jpg", ".jpeg", ".png")]


def publish(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.is_dir():
        shutil.rmtree(destination)
    elif destination.exists():
        destination.unlink()
    shutil.move(str(source), str(destination))
    print(f"Saved {destination.relative_to(REPO) if destination.is_relative_to(REPO) else destination}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pdf", type=Path, default=HERE / "printed_signs.pdf")
    parser.add_argument("--labels", type=Path, default=HERE / "printed_signs.json")
    parser.add_argument("--photos", type=Path, help="Optional JSON list of labeled phone photos of the printouts")
    parser.add_argument("--backgrounds", type=Path, help="Optional folder of sign-free photos to place pages on")
    parser.add_argument("--categories", nargs="+", default=list(CATEGORIES), choices=CATEGORIES)
    parser.add_argument(
        "--device",
        default="cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu",
    )
    parser.add_argument("--output", type=Path, default=HERE / "models")
    parser.add_argument("--work", type=Path, default=REPO / "data/.printed_training")
    parser.add_argument("--skip-export", action="store_true", help="Train and report only")
    parser.add_argument("--onnx-only", action="store_true",
                        help="Save only .onnx files (no coremltools needed); convert later with convert_coreml.py")
    parser.add_argument("--seed", type=int, default=1773)
    parser.add_argument("--resume", action="store_true",
                        help="Start from the last fine-tuned models in --output/onnx instead of the shipped ones")
    parser.add_argument("--save-every", type=int, default=10, help="Save weights every N epochs (0 = off)")
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--data", type=Path, help="Train on data pre-generated by generate_data.py")
    parser.add_argument("--workers", type=int, help="Frame-generation processes (default: CPU cores - 1, max 16)")
    parser.add_argument("--steps-per-epoch", type=int, default=40)
    parser.add_argument("--detector-epochs", type=int, default=25)
    parser.add_argument("--detector-lr", type=float, default=5e-4)
    parser.add_argument("--frozen-layers", type=int, default=0, help="YOLO layers kept fixed (10 = the backbone)")
    parser.add_argument("--reader-epochs", type=int, default=15)
    parser.add_argument("--reader-lr", type=float, default=3e-4)
    parser.add_argument("--reader-samples", type=int, default=1200)
    parser.add_argument("--frozen-blocks", type=int, default=0, help="MobileNetV3 feature blocks kept fixed")
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    cv2.setNumThreads(1)  # avoid oversubscribing the cores a cluster job is given
    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)

    pages = load_pages(args.pdf, args.labels)
    photos = load_photos(args.photos)
    backdrops = load_backdrops(args.backgrounds)
    print(f"{len(pages)} pages, {len(photos)} photos, {len(backdrops)} backgrounds, device {args.device}", flush=True)
    sample = args.work / "training_sample.jpg"
    save_sample(sample, args.categories, pages, photos, backdrops)
    print(f"What the models train on: {sample}", flush=True)

    for category in args.categories:
        if not pages_with(pages, category):
            print(f"No {category} signs in the labels; skipping", flush=True)
            continue
        train_detector(category, args, pages, photos, backdrops)
        train_reader(category, args, pages, photos, backdrops)


if __name__ == "__main__":
    main()
