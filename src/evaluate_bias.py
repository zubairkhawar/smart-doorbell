"""Stratified performance evaluation — the Distinction lever.

Expects a stratified test set under data/bias_test/, laid out as:

    data/bias_test/
        strata.csv                # columns: image, stratum_lighting, stratum_skin_tone, stratum_distance
        images/*.jpg
        labels/*.txt              # YOLO-format ground-truth

The `strata.csv` file lets us group images by lighting condition, apparent skin
tone (from FairFace or manual labelling), and target distance. We compute per-
stratum mAP and report the deltas that make bias visible.

Usage:
    python src/evaluate_bias.py
    python src/evaluate_bias.py --model models/yolov8n_doorbell.pt
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import (
    BIAS_CSV,
    BIAS_TEST_DIR,
    CLASS_NAMES,
    IMG_SIZE,
    YOLO_PRETRAINED,
    YOLO_TRAINED,
    device,
    ensure_dirs,
)

STRATA_COLUMNS = ["stratum_lighting", "stratum_skin_tone", "stratum_distance"]


def build_temp_yaml(images_dir: Path, labels_dir: Path) -> Path:
    """Ultralytics `val` needs a YAML pointing at a val split."""
    tmp = Path(tempfile.mkdtemp())
    (tmp / "images").symlink_to(images_dir.resolve())
    (tmp / "labels").symlink_to(labels_dir.resolve())
    payload = {
        "path": str(tmp),
        "train": "images",  # unused
        "val": "images",
        "names": {i: n for i, n in enumerate(CLASS_NAMES)},
    }
    yaml_path = tmp / "dataset.yaml"
    yaml_path.write_text(yaml.safe_dump(payload, sort_keys=False))
    return yaml_path


def evaluate_group(model, group_name: str, group_value: str, image_ids: list[str],
                   src_images: Path, src_labels: Path) -> dict:
    """Copy this stratum's images/labels into a temp folder and run val."""
    if not image_ids:
        return {"stratum": group_name, "value": group_value, "n": 0,
                "mAP50": float("nan"), "mAP50_95": float("nan")}

    tmp = Path(tempfile.mkdtemp())
    img_dir = tmp / "images"
    lbl_dir = tmp / "labels"
    img_dir.mkdir()
    lbl_dir.mkdir()

    for img_id in image_ids:
        src_img = src_images / img_id
        src_lbl = src_labels / f"{Path(img_id).stem}.txt"
        if src_img.exists() and src_lbl.exists():
            (img_dir / img_id).symlink_to(src_img.resolve())
            (lbl_dir / src_lbl.name).symlink_to(src_lbl.resolve())

    yaml_path = build_temp_yaml(img_dir, lbl_dir)
    metrics = model.val(data=str(yaml_path), imgsz=IMG_SIZE, verbose=False,
                        plots=False, device=device())
    return {
        "stratum": group_name,
        "value": group_value,
        "n": len(image_ids),
        "mAP50": float(metrics.box.map50),
        "mAP50_95": float(metrics.box.map),
    }


def main() -> None:
    ensure_dirs()

    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default=None)
    parser.add_argument("--size", default="n", choices=["n", "s", "m"])
    args = parser.parse_args()

    from ultralytics import YOLO

    weights = Path(args.model) if args.model else (
        YOLO_TRAINED[args.size] if YOLO_TRAINED[args.size].exists()
        else Path(YOLO_PRETRAINED[args.size])
    )
    print(f"[bias] evaluating {weights}")
    model = YOLO(str(weights))

    strata_csv = BIAS_TEST_DIR / "strata.csv"
    if not strata_csv.exists():
        print(f"[error] {strata_csv} missing. Create it with columns: "
              f"image,{','.join(STRATA_COLUMNS)}")
        return

    df = pd.read_csv(strata_csv)
    src_images = BIAS_TEST_DIR / "images"
    src_labels = BIAS_TEST_DIR / "labels"

    rows: list[dict] = []
    for stratum in STRATA_COLUMNS:
        if stratum not in df.columns:
            print(f"[skip] column {stratum} missing")
            continue
        for value, group in df.groupby(stratum):
            print(f"[bias] {stratum}={value}  n={len(group)}")
            rows.append(evaluate_group(
                model, stratum, str(value), group["image"].tolist(),
                src_images, src_labels,
            ))

    out = pd.DataFrame(rows)
    BIAS_CSV.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(BIAS_CSV, index=False)

    print("\n=== Per-stratum results ===")
    print(out.round(3).to_string(index=False))

    for stratum, sub in out.groupby("stratum"):
        if sub["mAP50"].notna().sum() >= 2:
            delta = sub["mAP50"].max() - sub["mAP50"].min()
            print(f"[delta] {stratum}: mAP50 spread = {delta:.3f}  "
                  f"(best={sub['mAP50'].max():.3f}, worst={sub['mAP50'].min():.3f})")

    print(f"\n[done] wrote {BIAS_CSV}")


if __name__ == "__main__":
    main()
