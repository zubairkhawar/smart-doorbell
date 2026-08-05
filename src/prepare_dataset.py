"""Prepare the merged person + package dataset in YOLO format.

Sources:
    - COCO 2017 val set: `person` class → class 0
    - Roboflow "Package Detection" dataset: `package` → class 1

Steps:
    1. Download COCO val2017 + annotations (or use a pre-supplied copy).
    2. Filter to images that contain `person`.
    3. Convert COCO bboxes to YOLO format (cx, cy, w, h normalised).
    4. Merge with a Roboflow-style package dataset copied to data/raw/packages/.
    5. Write dataset.yaml.
    6. Emit an 80/10/10 train/val/test split.

NOTE:
    Roboflow package datasets require a manual download step. This script
    expects `data/raw/packages/` to contain images/*.jpg and YOLO-format
    labels/*.txt (already class 0 in the source). The script will re-index to
    class 1 (the `package` class in our merged schema).

Run:
    python src/prepare_dataset.py
"""

from __future__ import annotations

import argparse
import json
import random
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

import yaml
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import (
    BIAS_TEST_DIR,
    CLASS_NAMES,
    DATASET_YAML,
    PROCESSED_DIR,
    RAW_DIR,
    ensure_dirs,
)

COCO_VAL_URL = "http://images.cocodataset.org/zips/val2017.zip"
COCO_ANN_URL = "http://images.cocodataset.org/annotations/annotations_trainval2017.zip"

MAX_COCO_PERSON_IMAGES = 3000
RANDOM_SEED = 42


def download_if_missing(url: str, dest: Path) -> None:
    if dest.exists():
        print(f"[skip] {dest.name} already exists.")
        return
    print(f"[download] {url} -> {dest}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(url, dest)


def unzip(zip_path: Path, out_dir: Path) -> None:
    if not zip_path.exists():
        return
    print(f"[unzip] {zip_path.name}")
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(out_dir)


def coco_to_yolo_bbox(bbox: list[float], img_w: int, img_h: int) -> tuple[float, float, float, float]:
    x, y, w, h = bbox
    cx = (x + w / 2) / img_w
    cy = (y + h / 2) / img_h
    return cx, cy, w / img_w, h / img_h


def prepare_coco_person(raw_coco_dir: Path, staging_dir: Path) -> list[Path]:
    """Extract person-class images and YOLO labels from COCO val2017."""
    ann_file = raw_coco_dir / "annotations" / "instances_val2017.json"
    img_dir = raw_coco_dir / "val2017"

    if not ann_file.exists() or not img_dir.exists():
        print("[warn] COCO not found — skipping person class.")
        return []

    print(f"[coco] Loading {ann_file}")
    with open(ann_file) as f:
        coco = json.load(f)

    images = {img["id"]: img for img in coco["images"]}
    person_cat_ids = [c["id"] for c in coco["categories"] if c["name"] == "person"]
    person_anns_by_img: dict[int, list[dict]] = {}
    for ann in coco["annotations"]:
        if ann["category_id"] in person_cat_ids and ann.get("iscrowd", 0) == 0:
            person_anns_by_img.setdefault(ann["image_id"], []).append(ann)

    print(f"[coco] Found {len(person_anns_by_img)} images with person annotations.")

    random.seed(RANDOM_SEED)
    selected_ids = random.sample(
        list(person_anns_by_img),
        k=min(MAX_COCO_PERSON_IMAGES, len(person_anns_by_img)),
    )

    staging_dir.mkdir(parents=True, exist_ok=True)
    (staging_dir / "images").mkdir(exist_ok=True)
    (staging_dir / "labels").mkdir(exist_ok=True)

    written: list[Path] = []
    for img_id in tqdm(selected_ids, desc="[coco] converting"):
        img_meta = images[img_id]
        src_img = img_dir / img_meta["file_name"]
        if not src_img.exists():
            continue

        dst_img = staging_dir / "images" / img_meta["file_name"]
        shutil.copy2(src_img, dst_img)

        label_lines = []
        for ann in person_anns_by_img[img_id]:
            cx, cy, w, h = coco_to_yolo_bbox(ann["bbox"], img_meta["width"], img_meta["height"])
            label_lines.append(f"0 {cx:.6f} {cy:.6f} {w:.6f} {h:.6f}")
        (staging_dir / "labels" / f"{Path(img_meta['file_name']).stem}.txt").write_text(
            "\n".join(label_lines)
        )
        written.append(dst_img)
    return written


def prepare_packages(raw_pkg_dir: Path, staging_dir: Path) -> list[Path]:
    """Copy Roboflow-format package dataset and remap class ids to 1."""
    if not raw_pkg_dir.exists():
        print(
            f"[warn] {raw_pkg_dir} not found. Download a Roboflow package "
            "dataset (YOLOv8 format) and extract it there so it contains "
            "train/images, train/labels (and optionally valid/*, test/*)."
        )
        return []

    staging_dir.mkdir(parents=True, exist_ok=True)
    (staging_dir / "images").mkdir(exist_ok=True)
    (staging_dir / "labels").mkdir(exist_ok=True)

    image_paths = list(raw_pkg_dir.rglob("*.jpg")) + list(raw_pkg_dir.rglob("*.png"))
    print(f"[packages] Found {len(image_paths)} package images.")

    written: list[Path] = []
    for img_path in tqdm(image_paths, desc="[packages] copying"):
        label_path = img_path.parent.parent / "labels" / f"{img_path.stem}.txt"
        if not label_path.exists():
            continue

        dst_img = staging_dir / "images" / f"pkg_{img_path.name}"
        dst_lbl = staging_dir / "labels" / f"pkg_{img_path.stem}.txt"
        shutil.copy2(img_path, dst_img)

        # Remap every class id in the source file to 1 (our `package` id).
        remapped = []
        for line in label_path.read_text().strip().splitlines():
            parts = line.split()
            if len(parts) != 5:
                continue
            _, cx, cy, w, h = parts
            remapped.append(f"1 {cx} {cy} {w} {h}")
        dst_lbl.write_text("\n".join(remapped))
        written.append(dst_img)
    return written


def split_dataset(all_images: list[Path], out_dir: Path,
                  train_ratio: float = 0.8, val_ratio: float = 0.1) -> None:
    random.seed(RANDOM_SEED)
    random.shuffle(all_images)
    n = len(all_images)
    n_train = int(n * train_ratio)
    n_val = int(n * val_ratio)
    splits = {
        "train": all_images[:n_train],
        "val": all_images[n_train:n_train + n_val],
        "test": all_images[n_train + n_val:],
    }

    for split, imgs in splits.items():
        img_out = out_dir / split / "images"
        lbl_out = out_dir / split / "labels"
        img_out.mkdir(parents=True, exist_ok=True)
        lbl_out.mkdir(parents=True, exist_ok=True)
        for src_img in tqdm(imgs, desc=f"[split:{split}]"):
            src_lbl = src_img.parent.parent / "labels" / f"{src_img.stem}.txt"
            if not src_lbl.exists():
                continue
            shutil.copy2(src_img, img_out / src_img.name)
            shutil.copy2(src_lbl, lbl_out / src_lbl.name)
        print(f"[split:{split}] {len(list(img_out.iterdir()))} images")


def write_dataset_yaml() -> None:
    payload = {
        "path": str(PROCESSED_DIR.resolve()),
        "train": "train/images",
        "val": "val/images",
        "test": "test/images",
        "names": {i: name for i, name in enumerate(CLASS_NAMES)},
    }
    DATASET_YAML.write_text(yaml.safe_dump(payload, sort_keys=False))
    print(f"[yaml] wrote {DATASET_YAML}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-coco-download", action="store_true",
                        help="Skip the ~1 GB COCO download step (use if you've placed it manually).")
    args = parser.parse_args()

    ensure_dirs()

    if not args.skip_coco_download:
        coco_zip = RAW_DIR / "val2017.zip"
        ann_zip = RAW_DIR / "annotations_trainval2017.zip"
        download_if_missing(COCO_VAL_URL, coco_zip)
        download_if_missing(COCO_ANN_URL, ann_zip)
        unzip(coco_zip, RAW_DIR / "coco")
        unzip(ann_zip, RAW_DIR / "coco")

    coco_root = RAW_DIR / "coco"
    person_staging = RAW_DIR / "_staging_person"
    pkg_staging = RAW_DIR / "_staging_package"

    person_imgs = prepare_coco_person(coco_root, person_staging)
    pkg_imgs = prepare_packages(RAW_DIR / "packages", pkg_staging)

    all_imgs = person_imgs + pkg_imgs
    if not all_imgs:
        print("[error] No images collected. Aborting.")
        return

    # Wipe old processed splits and re-emit.
    for split in ("train", "val", "test"):
        for sub in ("images", "labels"):
            target = PROCESSED_DIR / split / sub
            if target.exists():
                shutil.rmtree(target)

    split_dataset(all_imgs, PROCESSED_DIR)
    write_dataset_yaml()

    print(f"[done] Prepared {len(all_imgs)} images across {len(CLASS_NAMES)} classes.")
    print(f"[done] Bias test set folder: {BIAS_TEST_DIR}")
    print("Next: python src/train.py --size n --epochs 50")


if __name__ == "__main__":
    main()
