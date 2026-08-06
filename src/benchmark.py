"""Benchmark YOLOv8 variants (and a CNN baseline) on the same test set.

Metrics:
    - mAP@0.5, mAP@0.5:0.95 (Ultralytics val)
    - Params (M)
    - Model file size (MB)
    - Average CPU inference latency (ms) over N frames
    - MPS/CUDA latency where available
    - FPS
    - Simple energy proxy (params * latency, arbitrary units)

Writes: results/benchmark_results.csv

Usage:
    python src/benchmark.py
    python src/benchmark.py --warmup 20 --iters 200
"""

from __future__ import annotations

import argparse
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import (
    BENCHMARK_CSV,
    DATASET_YAML,
    IMG_SIZE,
    MODEL_SIZES,
    YOLO_PRETRAINED,
    YOLO_TRAINED,
    device,
    ensure_dirs,
)


def measure_latency(model, dev: str, iters: int, warmup: int) -> float:
    import torch
    dummy = np.random.randint(0, 255, (IMG_SIZE, IMG_SIZE, 3), dtype=np.uint8)
    for _ in range(warmup):
        model.predict(source=dummy, device=dev, verbose=False, imgsz=IMG_SIZE)
    samples = []
    for _ in range(iters):
        t0 = time.perf_counter()
        model.predict(source=dummy, device=dev, verbose=False, imgsz=IMG_SIZE)
        if dev not in ("cpu",):
            if torch.cuda.is_available():
                torch.cuda.synchronize()
            elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
                torch.mps.synchronize()
        samples.append((time.perf_counter() - t0) * 1000)
    return statistics.mean(samples)


def bench_ultralytics(size: str, warmup: int, iters: int) -> dict:
    """Run val + latency for one YOLOv8 variant, using SEPARATE model instances
    to avoid the 'Inference tensors do not track version counter' issue on
    torch 2.13 when val() and predict() share a model."""
    from ultralytics import YOLO

    weights = YOLO_TRAINED[size] if YOLO_TRAINED[size].exists() else Path(YOLO_PRETRAINED[size])
    print(f"\n[bench] YOLOv8{size} — weights: {weights}")

    row: dict = {"model": f"yolov8{size}", "weights": weights.name}

    # 1) mAP via a dedicated model instance.
    if DATASET_YAML.exists():
        try:
            val_model = YOLO(str(weights))
            metrics = val_model.val(data=str(DATASET_YAML), imgsz=IMG_SIZE,
                                    verbose=False, plots=False, device=device())
            row["mAP50"] = float(metrics.box.map50)
            row["mAP50_95"] = float(metrics.box.map)
            del val_model
        except Exception as e:
            print(f"[warn] val failed: {e}")
            row["mAP50"] = float("nan")
            row["mAP50_95"] = float("nan")
    else:
        row["mAP50"] = float("nan")
        row["mAP50_95"] = float("nan")

    # 2) Params + size + latency via a fresh model instance.
    lat_model = YOLO(str(weights))
    n_params = sum(p.numel() for p in lat_model.model.parameters())
    row["params_M"] = n_params / 1e6
    row["size_MB"] = weights.stat().st_size / (1024 * 1024)
    try:
        row["latency_cpu_ms"] = measure_latency(lat_model, "cpu", iters, warmup)
    except Exception as e:
        print(f"[warn] cpu latency failed: {e}")
        row["latency_cpu_ms"] = float("nan")
    try:
        dev = device()
        if dev != "cpu":
            lat_model2 = YOLO(str(weights))
            row[f"latency_{dev}_ms"] = measure_latency(lat_model2, dev, iters, warmup)
            del lat_model2
    except Exception as e:
        print(f"[warn] non-CPU latency failed: {e}")
    row["fps_cpu"] = 1000 / row["latency_cpu_ms"] if row.get("latency_cpu_ms") else 0
    row["energy_proxy"] = row["params_M"] * row["latency_cpu_ms"] if row.get("latency_cpu_ms") else float("nan")
    del lat_model
    return row


def bench_ssdlite(warmup: int, iters: int) -> dict:
    """CNN baseline — torchvision's SSDLite320 with MobileNetV3."""
    import torch
    import torchvision
    from torchvision.models.detection import ssdlite320_mobilenet_v3_large

    print("\n[bench] SSDLite320-MobileNetV3 (CNN baseline)")
    model = ssdlite320_mobilenet_v3_large(weights="DEFAULT")
    model.eval()

    dev = torch.device("cpu")
    model = model.to(dev)
    dummy = torch.randn(1, 3, 320, 320, device=dev)
    with torch.inference_mode():
        for _ in range(warmup):
            model(dummy)
        samples = []
        for _ in range(iters):
            t0 = time.perf_counter()
            model(dummy)
            samples.append((time.perf_counter() - t0) * 1000)
    latency = statistics.mean(samples)

    n_params = sum(p.numel() for p in model.parameters())
    weights_path = Path(torchvision.__file__).parent / "models" / "detection"
    row = {
        "model": "ssdlite320_mobilenetv3",
        "weights": "torchvision DEFAULT",
        "mAP50": float("nan"),   # different class set; not directly comparable on our data
        "mAP50_95": float("nan"),
        "params_M": n_params / 1e6,
        "size_MB": float("nan"),
        "latency_cpu_ms": latency,
        "fps_cpu": 1000 / latency,
        "energy_proxy": (n_params / 1e6) * latency,
    }
    return row


def main() -> None:
    ensure_dirs()

    parser = argparse.ArgumentParser()
    parser.add_argument("--warmup", type=int, default=10)
    parser.add_argument("--iters", type=int, default=100)
    parser.add_argument("--skip-baseline", action="store_true")
    args = parser.parse_args()

    rows: list[dict] = []
    for size in MODEL_SIZES:
        try:
            rows.append(bench_ultralytics(size, args.warmup, args.iters))
        except Exception as e:
            print(f"[error] benchmark for yolov8{size} failed: {e}")

    if not args.skip_baseline:
        try:
            rows.append(bench_ssdlite(args.warmup, args.iters))
        except Exception as e:
            print(f"[error] SSDLite baseline failed: {e}")

    df = pd.DataFrame(rows)
    BENCHMARK_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(BENCHMARK_CSV, index=False)

    print("\n=== Benchmark results ===")
    with pd.option_context("display.max_columns", None, "display.width", 160):
        print(df.round(3).to_string(index=False))
    print(f"\n[done] wrote {BENCHMARK_CSV}")


if __name__ == "__main__":
    main()
