# Chapter 3 — Methodology & Implementation

**Word budget:** 700–800 words. **LO:** LO2.

## Purpose
A reader with your dataset and hardware should be able to reproduce your
results. This chapter is *description* — the *analysis* comes in Ch. 4.

## Argument map

### §3.1 System overview (~100 words + a figure)
- Diagram: camera → YOLO inference → post-process → alert + CSV log.
- Highlight: no cloud endpoint. Data-flow arrows terminate on the device.
- Reference `src/detect_live.py` in the appendix.

### §3.2 Dataset construction (~150 words + a table)
- Sources: COCO 2017 `person` subset (cite `lin2014coco`) + Roboflow package set.
- Class re-mapping to `{0: person, 1: package}`.
- Split ratios: 80/10/10 train/val/test with fixed seed 42.
- Bias test set (`data/bias_test/`) — describe how it was stratified.
- Table: source, class, image count, licence.

### §3.3 Preprocessing (~100 words)
- Letterbox resize to 640×640.
- Mosaic augmentation (cite `bochkovskiy2020yolov4`).
- HSV colour jitter, horizontal flip.
- Normalisation handled inside Ultralytics loader.

### §3.4 Model architecture (~120 words)
- YOLOv8 backbone: modified CSPDarknet.
- Neck: PAN-FPN.
- Head: decoupled, anchor-free.
- Three variants trained: n / s / m — describe param counts and why you chose these three.

### §3.5 Training strategy (~130 words)
- Optimizer: SGD (Ultralytics default) with initial LR 0.01, momentum 0.937, weight decay 5e-4.
- Cosine LR schedule, 3-epoch warmup.
- 50 epochs, batch size 16, imgsz 640, early stopping patience 10.
- Hardware: [your machine]. Device: MPS / CUDA / CPU.
- Random seed 42 throughout — reproducibility statement.

### §3.6 Advanced CV task implemented (~80 words)
- **This satisfies Task 3 of the brief** — call it out explicitly.
- Object detection is the advanced task (per the brief's list).
- Justify why not segmentation (bbox is sufficient for alerting; segmentation adds compute for no incremental privacy benefit).

### §3.7 Deployment target (~60 words)
- Simulated edge: laptop CPU inference as a proxy for Jetson Nano / Coral TPU.
- Model export path: ONNX for cross-platform deployment (mention even if not fully tested).

### §3.8 Experimental setup for evaluation (~60 words)
- Test-set metrics defined here (mAP@0.5, mAP@0.5:0.95) — full analysis in Ch. 4.
- Benchmark protocol: 500 warm inferences on a fixed dummy tensor.
- Bias evaluation protocol: per-stratum mAP on `data/bias_test/`.

## Citation checklist
- [ ] `lin2014coco` — dataset provenance.
- [ ] `bochkovskiy2020yolov4` — augmentation techniques.
- [ ] Ultralytics documentation for training defaults.
- [ ] Reference the specific Roboflow dataset URL and version in a footnote.

## Common pitfalls
- ❌ Explaining what SGD is — assume postgraduate reader.
- ❌ Copy-pasting Ultralytics config docs — paraphrase or cite them.
- ❌ No reproducibility statement — examiners look for this.
- ❌ Forgetting to name-check the "advanced CV task" — the brief requires it explicitly.

## Self-review checklist
- [ ] Word count 700–800.
- [ ] System diagram figure included and captioned.
- [ ] Dataset table included and captioned.
- [ ] All numeric hyperparameters explicit (not "standard settings").
- [ ] Random seed documented.
- [ ] Advanced CV task named explicitly.
