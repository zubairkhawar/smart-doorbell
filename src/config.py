"""Central configuration for the smart-doorbell project."""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
BIAS_TEST_DIR = DATA_DIR / "bias_test"

MODELS_DIR = PROJECT_ROOT / "models"
RESULTS_DIR = PROJECT_ROOT / "results"
LOGS_DIR = PROJECT_ROOT / "logs"
RUNS_DIR = PROJECT_ROOT / "runs"

CLASS_NAMES: list[str] = ["person", "package"]
CLASS_TO_ID: dict[str, int] = {name: i for i, name in enumerate(CLASS_NAMES)}

DATASET_YAML = PROCESSED_DIR / "dataset.yaml"

IMG_SIZE = 640
BATCH_SIZE = 16
DEFAULT_EPOCHS = 50
CONF_THRESHOLD = 0.35
IOU_THRESHOLD = 0.5
DEDUP_WINDOW_SEC = 5.0

MODEL_SIZES: list[str] = ["n", "s", "m"]
YOLO_PRETRAINED = {size: f"yolov8{size}.pt" for size in MODEL_SIZES}
YOLO_TRAINED = {size: MODELS_DIR / f"yolov8{size}_doorbell.pt" for size in MODEL_SIZES}

EVENT_LOG = LOGS_DIR / "events.csv"
BENCHMARK_CSV = RESULTS_DIR / "benchmark_results.csv"
BIAS_CSV = RESULTS_DIR / "bias_results.csv"


def ensure_dirs() -> None:
    """Create all runtime folders if missing."""
    for d in (DATA_DIR, RAW_DIR, PROCESSED_DIR, BIAS_TEST_DIR, MODELS_DIR,
              RESULTS_DIR, LOGS_DIR, RUNS_DIR):
        d.mkdir(parents=True, exist_ok=True)


def device() -> str:
    """Pick the best available torch device."""
    try:
        import torch
    except ImportError:
        return "cpu"
    if torch.cuda.is_available():
        return "0"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"
