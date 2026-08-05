"""Run detection on a pre-recorded video — safe demo fallback.

Usage:
    python src/detect_video.py --video data/raw/demo.mp4
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import CLASS_NAMES, CONF_THRESHOLD, IOU_THRESHOLD, MODEL_SIZES
from src.detect_live import CLASS_COLORS, draw_overlay, load_model, pick_model_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True)
    parser.add_argument("--model", default=None)
    parser.add_argument("--size", choices=MODEL_SIZES, default="n")
    parser.add_argument("--conf", type=float, default=CONF_THRESHOLD)
    parser.add_argument("--iou", type=float, default=IOU_THRESHOLD)
    parser.add_argument("--save", default=None, help="Optional path to write annotated .mp4")
    args = parser.parse_args()

    model_path = Path(args.model) if args.model else pick_model_path(args.size)
    model_tag = model_path.stem
    model = load_model(model_path)

    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        raise SystemExit(f"[error] Cannot open {args.video}")

    writer = None
    if args.save:
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS) or 30
        writer = cv2.VideoWriter(args.save, cv2.VideoWriter_fourcc(*"mp4v"),
                                 fps, (w, h))

    event_count = 0
    fps_smoothed = 0.0
    fps_alpha = 0.9
    while True:
        t0 = time.perf_counter()
        ok, frame = cap.read()
        if not ok:
            break

        infer_t0 = time.perf_counter()
        results = model.predict(source=frame, conf=args.conf, iou=args.iou, verbose=False)
        latency_ms = (time.perf_counter() - infer_t0) * 1000

        r = results[0]
        for b in r.boxes:
            cls_id = int(b.cls)
            cls_name = r.names.get(cls_id, str(cls_id))
            if cls_name not in ("person", "package"):
                continue
            conf = float(b.conf)
            x1, y1, x2, y2 = [int(v) for v in b.xyxy[0].tolist()]
            colour = CLASS_COLORS.get(cls_name, (255, 255, 255))
            cv2.rectangle(frame, (x1, y1), (x2, y2), colour, 2)
            cv2.putText(frame, f"{cls_name} {conf:.2f}", (x1 + 2, y1 - 6),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, colour, 2)
            event_count += 1

        frame_time = time.perf_counter() - t0
        fps_smoothed = fps_alpha * fps_smoothed + (1 - fps_alpha) * (1.0 / max(frame_time, 1e-6))
        draw_overlay(frame, model_tag, fps_smoothed, latency_ms, event_count)

        cv2.imshow("Smart Doorbell — Video Playback", frame)
        if writer is not None:
            writer.write(frame)
        if (cv2.waitKey(1) & 0xFF) == ord("q"):
            break

    cap.release()
    if writer is not None:
        writer.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
