"""Run pretrained YOLOv8n on sample images and save annotated outputs.

This is a quick end-to-end proof that the pipeline works, without needing
a webcam or fine-tuned weights. Uses COCO-pretrained YOLOv8n.

Note: COCO classes include 'person' but NOT 'package'. This demo therefore
proves the person-detection half of the doorbell. Package detection needs
the fine-tuned weights produced by src/train.py after adding the Roboflow
package dataset.

Run:
    python src/run_demo.py
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

from ultralytics import YOLO

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import PROJECT_ROOT

OUT_DIR = PROJECT_ROOT / "results" / "demo_output"
SAMPLES = [
    PROJECT_ROOT / "data" / "raw" / "demo_person.jpg",
    PROJECT_ROOT / "data" / "raw" / "demo_person2.jpg",
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    model = YOLO("yolov8n.pt")  # auto-downloads ~6 MB weights on first run

    for img_path in SAMPLES:
        if not img_path.exists():
            print(f"[skip] {img_path} missing")
            continue

        print(f"\n[run] inference on {img_path.name}")
        t0 = time.perf_counter()
        results = model.predict(
            source=str(img_path),
            conf=0.35,
            iou=0.5,
            verbose=False,
            save=True,
            project=str(OUT_DIR),
            name="",
            exist_ok=True,
        )
        latency_ms = (time.perf_counter() - t0) * 1000

        r = results[0]
        print(f"  latency: {latency_ms:.1f} ms")
        print(f"  detections ({len(r.boxes)}):")

        for i, b in enumerate(r.boxes):
            cls_id = int(b.cls)
            cls_name = r.names.get(cls_id, str(cls_id))
            conf = float(b.conf)
            x1, y1, x2, y2 = [int(v) for v in b.xyxy[0].tolist()]
            print(f"    [{i}] {cls_name:12s} conf={conf:.3f}  bbox=({x1},{y1})-({x2},{y2})")

    print(f"\n[done] annotated images saved under {OUT_DIR}/")
    for p in sorted(OUT_DIR.rglob("*.jpg")):
        print(f"       {p.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
