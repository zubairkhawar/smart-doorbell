"""Live webcam object detection — the demo binary.

Features:
    - Reads webcam frames via OpenCV.
    - Runs YOLO inference each frame.
    - Draws bounding boxes with class name + confidence.
    - Overlays model name, FPS, inference latency (ms), event count.
    - Deduplicates alerts per class within DEDUP_WINDOW_SEC.
    - Appends each new event to logs/events.csv.
    - Sends a desktop notification via plyer.
    - Keys: n / s / m to swap model (loads from models/), q to quit,
            r to reset the event log, p to pause overlay.

Run:
    python src/detect_live.py
    python src/detect_live.py --model models/yolov8n_doorbell.pt --camera 0
"""

from __future__ import annotations

import argparse
import csv
import sys
import time
from datetime import datetime
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import (
    CLASS_NAMES,
    CONF_THRESHOLD,
    DEDUP_WINDOW_SEC,
    EVENT_LOG,
    IOU_THRESHOLD,
    MODEL_SIZES,
    YOLO_PRETRAINED,
    YOLO_TRAINED,
    ensure_dirs,
)

CLASS_COLORS = {
    "person": (0, 200, 255),
    "package": (0, 255, 120),
    # Package-adjacent COCO classes shown when the fine-tuned model isn't loaded yet.
    "suitcase": (0, 255, 120),
    "backpack": (0, 255, 120),
    "handbag": (0, 255, 120),
}

# Classes surfaced by the doorbell (broadened for the pretrained-COCO fallback).
_ALLOWED_CLASSES = {"person", "package", "suitcase", "backpack", "handbag"}


def load_model(path: Path | str):
    from ultralytics import YOLO
    print(f"[model] loading {path}")
    return YOLO(str(path))


def pick_model_path(size: str) -> Path:
    """Prefer fine-tuned weights, fall back to pretrained COCO weights."""
    trained = YOLO_TRAINED.get(size)
    if trained and trained.exists():
        return trained
    print(f"[warn] Trained {size} weights not found. Falling back to pretrained {YOLO_PRETRAINED[size]}.")
    return Path(YOLO_PRETRAINED[size])


def append_event(model_tag: str, cls: str, conf: float,
                 box: tuple[int, int, int, int]) -> None:
    EVENT_LOG.parent.mkdir(parents=True, exist_ok=True)
    new_file = not EVENT_LOG.exists()
    with open(EVENT_LOG, "a", newline="") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["timestamp", "class", "confidence",
                        "bbox_x", "bbox_y", "bbox_w", "bbox_h", "model"])
        x, y, ww, hh = box
        w.writerow([datetime.now().isoformat(timespec="seconds"),
                    cls, f"{conf:.3f}", x, y, ww, hh, model_tag])


_NOTIFY_DISABLED = False


def notify(title: str, message: str) -> None:
    global _NOTIFY_DISABLED
    if _NOTIFY_DISABLED:
        return
    try:
        from plyer import notification
        notification.notify(title=title, message=message,
                            app_name="Smart Doorbell", timeout=3)
    except BaseException as e:
        # Never let a notification failure crash the detector.
        _NOTIFY_DISABLED = True
        print(f"[notify] disabled after error: {e}")


def draw_overlay(frame, model_tag: str, fps: float, latency_ms: float,
                 event_count: int, show_privacy_badge: bool = True) -> None:
    h, w = frame.shape[:2]
    lines = [
        f"model: {model_tag}",
        f"fps:   {fps:5.1f}",
        f"lat:   {latency_ms:5.1f} ms",
        f"events: {event_count}",
    ]
    y = 24
    for line in lines:
        cv2.putText(frame, line, (12, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 3)
        cv2.putText(frame, line, (12, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        y += 22

    if show_privacy_badge:
        badge = "LOCAL INFERENCE - NO CLOUD UPLOAD"
        (tw, th), _ = cv2.getTextSize(badge, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
        x0 = w - tw - 20
        cv2.rectangle(frame, (x0 - 6, 6), (w - 6, th + 18), (40, 120, 40), -1)
        cv2.putText(frame, badge, (x0, th + 12), cv2.FONT_HERSHEY_SIMPLEX,
                    0.5, (255, 255, 255), 1)


def main() -> None:
    ensure_dirs()

    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default=None,
                        help="Path to a .pt file. Overrides --size.")
    parser.add_argument("--size", choices=MODEL_SIZES, default="n",
                        help="Model size to load from models/ (n/s/m).")
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--conf", type=float, default=CONF_THRESHOLD)
    parser.add_argument("--iou", type=float, default=IOU_THRESHOLD)
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    args = parser.parse_args()

    current_size = args.size
    model_path = Path(args.model) if args.model else pick_model_path(current_size)
    model_tag = model_path.stem
    model = load_model(model_path)

    cap = cv2.VideoCapture(args.camera)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, args.width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, args.height)
    if not cap.isOpened():
        raise SystemExit(f"[error] Cannot open camera index {args.camera}.")

    last_seen: dict[str, float] = {}
    event_count = 0
    show_overlay = True
    fps_alpha = 0.9
    fps_smoothed = 0.0

    print("[keys] q=quit  n/s/m=swap model  r=reset log  p=toggle overlay")

    try:
        while True:
            t0 = time.perf_counter()
            ok, frame = cap.read()
            if not ok:
                print("[warn] frame grab failed")
                break

            infer_t0 = time.perf_counter()
            results = model.predict(
                source=frame, conf=args.conf, iou=args.iou, verbose=False,
                classes=list(range(len(CLASS_NAMES))) if "doorbell" in model_tag else None,
            )
            latency_ms = (time.perf_counter() - infer_t0) * 1000

            r = results[0]
            for b in r.boxes:
                cls_id = int(b.cls)
                # Ultralytics COCO weights use different class map; guard by name.
                cls_name = r.names.get(cls_id, str(cls_id))
                if cls_name not in _ALLOWED_CLASSES:
                    continue
                conf = float(b.conf)
                x1, y1, x2, y2 = [int(v) for v in b.xyxy[0].tolist()]
                colour = CLASS_COLORS.get(cls_name, (255, 255, 255))
                cv2.rectangle(frame, (x1, y1), (x2, y2), colour, 2)
                label = f"{cls_name} {conf:.2f}"
                (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)
                cv2.rectangle(frame, (x1, y1 - th - 8), (x1 + tw + 4, y1), colour, -1)
                cv2.putText(frame, label, (x1 + 2, y1 - 4),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)

                now = time.time()
                if now - last_seen.get(cls_name, 0.0) > DEDUP_WINDOW_SEC:
                    last_seen[cls_name] = now
                    event_count += 1
                    append_event(model_tag, cls_name, conf,
                                 (x1, y1, x2 - x1, y2 - y1))
                    notify(f"{cls_name.title()} at door",
                           f"conf {conf:.2f}  {datetime.now().strftime('%H:%M:%S')}")

            frame_time = time.perf_counter() - t0
            fps_instant = 1.0 / max(frame_time, 1e-6)
            fps_smoothed = fps_alpha * fps_smoothed + (1 - fps_alpha) * fps_instant

            if show_overlay:
                draw_overlay(frame, model_tag, fps_smoothed, latency_ms, event_count)

            cv2.imshow("Smart Doorbell — Local Inference", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("p"):
                show_overlay = not show_overlay
            if key == ord("r"):
                if EVENT_LOG.exists():
                    EVENT_LOG.unlink()
                event_count = 0
                print("[log] reset")
            if key in (ord("n"), ord("s"), ord("m")):
                new_size = chr(key)
                if new_size != current_size:
                    current_size = new_size
                    model_path = pick_model_path(current_size)
                    model_tag = model_path.stem
                    model = load_model(model_path)
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print(f"[done] {event_count} events logged to {EVENT_LOG}")


if __name__ == "__main__":
    main()
