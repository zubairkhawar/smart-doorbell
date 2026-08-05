"""Bootstrap the stratified bias test set.

Creates:
    data/bias_test/
        images/          # you populate this
        labels/          # you populate this (YOLO-format)
        strata.csv       # template with example rows

Suggested workflow:
    1. Copy 30-60 test images into data/bias_test/images/ across a mix of
       lighting conditions and (for person images) apparent demographics.
       Use FairFace subsets or self-captured images.
    2. Copy or create matching YOLO-format labels into data/bias_test/labels/.
    3. Edit strata.csv so every image has: stratum_lighting,
       stratum_skin_tone (person images only), stratum_distance.
    4. Run: make bias

Run:
    python src/init_bias_test.py
    python src/init_bias_test.py --auto  # auto-fill strata from images/ folder
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import BIAS_TEST_DIR, ensure_dirs

STRATA_HEADER = [
    "image",
    "stratum_lighting",     # bright | dim | night
    "stratum_skin_tone",    # I | II | III | IV | V | VI (Fitzpatrick) or 'na'
    "stratum_distance",     # near | mid | far
    "notes",
]

EXAMPLE_ROWS = [
    ["example_daylight.jpg",   "bright", "na", "mid",  "package on porch, midday"],
    ["example_dim_indoor.jpg", "dim",    "na", "near", "package indoors, cloudy"],
    ["example_person_night.jpg", "night", "IV", "mid", "person, streetlight only"],
    ["example_person_day.jpg",   "bright", "II", "far", "person walking past"],
]


def main() -> None:
    ensure_dirs()

    parser = argparse.ArgumentParser()
    parser.add_argument("--auto", action="store_true",
                        help="Populate strata.csv from images already in data/bias_test/images/, "
                             "leaving stratum columns blank for you to fill.")
    args = parser.parse_args()

    images_dir = BIAS_TEST_DIR / "images"
    labels_dir = BIAS_TEST_DIR / "labels"
    images_dir.mkdir(parents=True, exist_ok=True)
    labels_dir.mkdir(parents=True, exist_ok=True)
    strata_path = BIAS_TEST_DIR / "strata.csv"

    if strata_path.exists():
        print(f"[skip] {strata_path} already exists.")
    else:
        with open(strata_path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(STRATA_HEADER)
            if args.auto:
                imgs = sorted(p.name for p in images_dir.glob("*")
                              if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
                for name in imgs:
                    w.writerow([name, "", "", "", ""])
                print(f"[auto] Wrote {len(imgs)} rows to {strata_path} — fill in the strata columns.")
            else:
                for row in EXAMPLE_ROWS:
                    w.writerow(row)
                print(f"[done] Wrote example strata.csv template to {strata_path}")

    print("\nNext:")
    print(f"  1. Populate {images_dir} with 30-60 test images.")
    print(f"  2. Populate {labels_dir} with matching YOLO-format labels.")
    print(f"  3. Edit {strata_path} so every image is stratified.")
    print("  4. Run: make bias")


if __name__ == "__main__":
    main()
