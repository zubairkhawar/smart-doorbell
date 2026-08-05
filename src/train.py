"""Fine-tune YOLOv8 on the merged person+package dataset.

Usage:
    python src/train.py --size n --epochs 50
    python src/train.py --size all --epochs 50
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import (
    BATCH_SIZE,
    DATASET_YAML,
    DEFAULT_EPOCHS,
    IMG_SIZE,
    MODEL_SIZES,
    MODELS_DIR,
    RUNS_DIR,
    YOLO_PRETRAINED,
    YOLO_TRAINED,
    device,
    ensure_dirs,
)


def train_one(size: str, epochs: int, imgsz: int, batch: int, dev: str) -> None:
    from ultralytics import YOLO  # heavy import kept lazy

    if not DATASET_YAML.exists():
        raise SystemExit(
            f"[error] {DATASET_YAML} missing. Run: python src/prepare_dataset.py first."
        )

    pretrained = YOLO_PRETRAINED[size]
    run_name = f"yolov8{size}"

    print(f"[train] size={size} epochs={epochs} imgsz={imgsz} device={dev}")
    model = YOLO(pretrained)
    model.train(
        data=str(DATASET_YAML),
        epochs=epochs,
        imgsz=imgsz,
        batch=batch,
        device=dev,
        project=str(RUNS_DIR / "doorbell"),
        name=run_name,
        patience=10,
        cache=True,
        exist_ok=True,
        seed=42,
        verbose=True,
    )

    best = RUNS_DIR / "doorbell" / run_name / "weights" / "best.pt"
    dest = YOLO_TRAINED[size]
    dest.parent.mkdir(parents=True, exist_ok=True)
    if best.exists():
        shutil.copy2(best, dest)
        print(f"[train] Copied best weights -> {dest}")
    else:
        print(f"[warn] Best weights not found at {best}")


def main() -> None:
    ensure_dirs()

    parser = argparse.ArgumentParser()
    parser.add_argument("--size", choices=[*MODEL_SIZES, "all"], default="n")
    parser.add_argument("--epochs", type=int, default=DEFAULT_EPOCHS)
    parser.add_argument("--imgsz", type=int, default=IMG_SIZE)
    parser.add_argument("--batch", type=int, default=BATCH_SIZE)
    parser.add_argument("--device", default=None,
                        help="Override device (mps / cpu / 0). Default: auto-detect.")
    args = parser.parse_args()

    dev = args.device or device()
    sizes = MODEL_SIZES if args.size == "all" else [args.size]
    for size in sizes:
        train_one(size, args.epochs, args.imgsz, args.batch, dev)


if __name__ == "__main__":
    main()
