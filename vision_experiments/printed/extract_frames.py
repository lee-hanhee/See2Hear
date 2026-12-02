"""Save frames from a phone video as background/negative images for generate_data.py --backgrounds.

Film the demo space (walls, doors, posters, screens, other signs) WITHOUT the printed target signs in view,
then, from the repository root:

    python vision_experiments/printed/extract_frames.py room.mov --out data/printed_backgrounds
    python vision_experiments/printed/generate_data.py --out data/printed_dataset --backgrounds data/printed_backgrounds

Every background is used both behind the printed pages and on its own as a frame with no sign.
"""

import argparse
from pathlib import Path

import cv2


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("video", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--every", type=int, default=10, help="Keep one frame in this many")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    capture = cv2.VideoCapture(str(args.video))  # applies the recording's rotation
    index = saved = 0
    while True:
        ok, frame = capture.read()
        if not ok:
            break
        if index % args.every == 0:
            height, width = frame.shape[:2]
            if width > height:  # keep frames upright and portrait, like the app's camera frames
                frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)
            cv2.imwrite(str(args.out / f"{args.video.stem}_{index:06d}.jpg"), frame, [cv2.IMWRITE_JPEG_QUALITY, 92])
            saved += 1
        index += 1
    print(f"Saved {saved} frames to {args.out}")


if __name__ == "__main__":
    main()
