# Chapter 2 — Literature Review & Architectural Comparison

**Word budget:** 700–800 words. **LO:** LO1.

## Purpose
Convince the reader you've critically reviewed the object-detection landscape
and that YOLOv8 is a *justified* choice for this specific edge use-case — not
"the model everyone uses."

## Argument map — write in this order

### §2.1 The detection problem (~80 words)
- Formal definition: bounding-box localisation + classification.
- Two families: two-stage (region proposal + refine) vs one-stage (dense prediction).

### §2.2 Two-stage CNN detectors (~130 words)
- R-CNN → Fast R-CNN → Faster R-CNN (cite `ren2015faster`).
- Strengths: accuracy on small objects, mature codebase.
- Weaknesses: latency, model size, energy.
- Unsuited for battery-powered edge.

### §2.3 One-stage CNN detectors (~130 words)
- SSD (cite `liu2016ssd`) and SSDLite with MobileNet backbone (cite `howard2019mobilenetv3`).
- **This is your CNN baseline for Chapter 4** — flag it here.
- Strengths: dense-prediction speed.
- Weaknesses: historically weaker on small objects.

### §2.4 YOLO evolution (~180 words)
- YOLOv3 to v8 progression (cite `redmon2018yolov3`, `bochkovskiy2020yolov4`, `ultralytics2023yolov8`).
- Key innovations to note briefly: anchor-free (v8), decoupled head, CSP backbone, mosaic augmentation.
- Cite `terven2023yolo` for the comprehensive survey.

### §2.5 Transformer detectors (~100 words)
- DETR (cite `carion2020detr`) and its descendants.
- Strengths: end-to-end, no NMS, strong on complex scenes.
- Weaknesses: attention cost quadratic in sequence length; heavy for edge.
- Explicitly justify **NOT** picking DETR for this use-case — this shows judgement.

### §2.6 Justification of YOLOv8 for this project (~130 words)
- Tie the choice back to the doorbell requirements:
  - Real-time on low-power CPU / edge accelerator.
  - Small model size for OTA updates.
  - Well-supported export path (ONNX, TFLite, CoreML) for future hardware.
  - Active tooling ecosystem for reproducibility.
- Reference *specific requirements* — not "YOLO is the best."

### §2.7 Comparative summary table (~50 words + a table)
- Rows: Faster R-CNN, SSDLite, YOLOv8n/s/m, DETR.
- Columns: architecture family, params, mAP on COCO (from cited leaderboard), latency class, edge-suitable? (Y/N/Partial).

## Citation checklist for this chapter
- [ ] `ren2015faster` — two-stage baseline.
- [ ] `liu2016ssd` — SSD.
- [ ] `howard2019mobilenetv3` — MobileNet backbone.
- [ ] `redmon2018yolov3` — YOLO baseline.
- [ ] `bochkovskiy2020yolov4` — YOLOv4 techniques.
- [ ] `ultralytics2023yolov8` — the exact model you use.
- [ ] `terven2023yolo` — survey overview.
- [ ] `carion2020detr` — transformer detectors.

Aim for ~7 refs in this chapter alone.

## Common pitfalls
- ❌ Chronological history of every YOLO version — bloats the word count without argument.
- ❌ Not justifying why NOT to pick alternatives — examiners reward "I considered X and rejected it because Y."
- ❌ Citing only Ultralytics blog posts — need peer-reviewed papers to hit the min-4-journals bar.

## Self-review checklist
- [ ] Word count 700–800.
- [ ] At least one paragraph *rejects* an alternative with a reason.
- [ ] Comparative table present.
- [ ] All refs Harvard/APA-formatted (pick one, stay consistent).
