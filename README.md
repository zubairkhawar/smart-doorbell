# Smart Doorbell — Privacy-Preserving Edge Object Detection

Coursework project for **AIN7402 Computer Vision and Deep Learning** (MSc AI).

**Thesis.** On-device edge inference using YOLOv8 is a technically viable and
ethically superior alternative to cloud-connected smart doorbells (e.g. Ring),
at a quantifiable accuracy/latency cost.

Two detection classes: `person`, `package`.
Everything runs locally — no video ever leaves the device.

---

## Quick start

```bash
# 1. Create virtualenv and install
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 2. Prepare dataset (downloads / converts COCO person + package sets)
python src/prepare_dataset.py

# 3. Train the three model variants
python src/train.py --size n --epochs 50
python src/train.py --size s --epochs 50
python src/train.py --size m --epochs 50
# or: python src/train.py --size all --epochs 50

# 4. Benchmark
python src/benchmark.py

# 5. Bias / robustness evaluation
python src/evaluate_bias.py

# 6. Live demo
python src/detect_live.py
# keys: n / s / m to switch model, q to quit, r to reset log
```

## Repo layout

```
smart-doorbell/
├── .vscode/               # VS Code workspace configs (launch, tasks, settings)
├── data/
│   ├── raw/               # downloaded COCO / package datasets
│   ├── processed/         # YOLO-format train/val/test
│   └── bias_test/         # stratified fairness test set
├── models/                # trained .pt weights
├── src/                   # all Python source
├── notebooks/             # exploration, error, bias analysis
├── results/               # benchmark CSVs, curves, matrices
├── logs/                  # runtime detection event log
├── report/                # report.docx + figures + references.bib
├── presentation/          # slides.pptx + demo_backup.mp4
├── requirements.txt
└── README.md
```

## Python version

Written and tested against Python 3.11 / 3.12. If you're on Python 3.13 and
Ultralytics or PyTorch install fails, use pyenv or conda to pin 3.11.

## Hardware

- **Preferred:** Apple Silicon (M1+) — training uses `device="mps"`.
- **Fallback:** CPU — reduce epochs and use only YOLOv8n.
- **Optional:** CUDA GPU — set `device=0`.

## Datasets

| Source | Class | Notes |
|---|---|---|
| COCO 2017 `person` subset | person | Subsample ~5k via prepare_dataset.py |
| Roboflow "Package Detection" | package | Manual download step — see prepare_dataset.py |
| FairFace | (bias test) | Test-only, never used for training |

## Licence & ethics note

Datasets carry their own licences (COCO: CC-BY 4.0 / Roboflow: varies per set /
FairFace: CC-BY 4.0). See each source before redistribution.

This project explicitly does **not** implement face recognition. Person
detection returns a bounding box only. This design decision is discussed in
Chapter 5 of the report (EU AI Act limited-risk classification).
