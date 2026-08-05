# Chapter 4 — Evaluation & Performance Analysis

**Word budget:** 600–700 words. **LO:** LO2.

> **This is the second-biggest Distinction lever after Ch. 5.** Merit-tier
> chapters describe results. Distinction-tier chapters *interpret* them.

## Purpose
Present results honestly and interpret them critically. Compare to a baseline.
Analyse error patterns. Discuss bias. Discuss generalisation.

## Argument map

### §4.1 Metrics used (~60 words)
- mAP@0.5, mAP@0.5:0.95 (COCO-style) — cite `padilla2021survey`.
- Latency (ms), FPS, model size (MB), params (M).
- Justify why you did NOT prioritise Precision/Recall/F1 individually (mAP already integrates them across confidence thresholds).

### §4.2 Overall benchmark results (~150 words + a table)
- Insert `results/benchmark_results.csv` as a formatted table.
- 4 rows: YOLOv8n, YOLOv8s, YOLOv8m, SSDLite (CNN baseline).
- Highlight the Pareto frontier — which models dominate on which axis.
- One-sentence takeaway per row.
- Compare your absolute numbers to COCO leaderboard values from `terven2023yolo` — put your work in context.
- **Table 4.1** — Benchmark comparison (render as a native Word table from `results/benchmark_results.csv`).
- **Figure 4.4** (optional) — `report/figures/ch4_eval/fig_4_4_benchmark_bars.png` bar chart.

### §4.3 Training dynamics (~80 words + a figure)
- Insert training loss + mAP curves (Ultralytics auto-generates in `runs/doorbell/*/`).
- Comment on convergence: did any model overfit? Did early stopping trigger?
- **Figure 4.1** — `report/figures/ch4_eval/fig_4_1_training_curves.png` (copy from `runs/doorbell/yolov8n/results.png`).

### §4.4 Confusion matrix / class-level performance (~80 words + a figure)
- Per-class Precision, Recall from Ultralytics `val`.
- Comment on the person vs package tradeoff.
- Identify the dominant confusion (usually package↔false-positive).
- **Figure 4.2** — `report/figures/ch4_eval/fig_4_2_confusion_matrix.png` (copy from `runs/doorbell/yolov8n/confusion_matrix_normalized.png`).
- **Figure 4.3** — `report/figures/ch4_eval/fig_4_3_pr_curve.png` (copy from `runs/doorbell/yolov8n/PR_curve.png`).

### §4.5 Bias & robustness analysis (~180 words + a figure)
- **Distinction gold.** Insert `results/bias_results.csv` and the bar chart from `notebooks/03_bias_analysis.ipynb`.
- Report Δ mAP@0.5 across each stratum:
  - Lighting: bright / dim / night.
  - Skin tone (person class only): Fitzpatrick I–VI.
  - Distance: near / mid / far.
- Interpret: *why* does performance drop at night? (Low SNR, receptive-field mismatch, dataset composition.)
- Interpret: *why* does the skin-tone delta persist? (COCO underrepresentation; cite `buolamwini2018gendershades`, `wilson2019predictive`.)
- Frame the deltas as *evidence* for Ch. 5's ethics argument.
- **Table 4.2** — Bias / robustness deltas (render as a native Word table from `results/bias_results.csv`).
- **Figure 4.5** — `report/figures/ch4_eval/fig_4_5_bias_by_stratum.png` (auto-saved by `notebooks/03_bias_analysis.ipynb`).

### §4.6 Qualitative examples (~50 words + a 2×3 grid)
- 3 correct detections + 3 failures.
- Caption each with what happened and why you think so.
- **Figure 4.6** — `report/figures/ch4_eval/fig_4_6_qualitative_grid.png` (2×3 composite of live-detection screenshots).

### §4.7 Generalisation & limitations (~80 words)
- Cross-domain: how would it perform on a different door / different climate?
- Small-object limits.
- Adversarial: not tested — flag as limitation.

### §4.8 Comparison with baseline (~50 words)
- YOLOv8n vs SSDLite on same test set.
- One-sentence verdict: which wins on which metric.

## Citation checklist
- [ ] `padilla2021survey` — metrics.
- [ ] `terven2023yolo` — leaderboard context.
- [ ] `wilson2019predictive` — bias framing.
- [ ] `buolamwini2018gendershades` — bias framing.

## Common pitfalls (Merit ceiling triggers)
- ❌ Describing the table without interpreting it.
- ❌ No bias analysis — this caps you at Merit.
- ❌ Not comparing to a baseline.
- ❌ Reporting mAP without confidence intervals or run-to-run variance (mention this as a limitation if you can't do it).
- ❌ Cherry-picking only good qualitative examples.

## Figures / tables in this chapter
| ID | Content | Source | File |
|---|---|---|---|
| Fig 4.1 | Training curves | Ultralytics | `figures/ch4_eval/fig_4_1_training_curves.png` |
| Fig 4.2 | Confusion matrix | Ultralytics | `figures/ch4_eval/fig_4_2_confusion_matrix.png` |
| Fig 4.3 | PR curves | Ultralytics | `figures/ch4_eval/fig_4_3_pr_curve.png` |
| Fig 4.4 | Benchmark bar chart (optional) | Notebook | `figures/ch4_eval/fig_4_4_benchmark_bars.png` |
| Fig 4.5 | Bias deltas per stratum | Notebook 03 | `figures/ch4_eval/fig_4_5_bias_by_stratum.png` |
| Fig 4.6 | Qualitative 2×3 grid | Live-detect screenshots | `figures/ch4_eval/fig_4_6_qualitative_grid.png` |
| Tab 4.1 | Benchmark table | Native Word from CSV | (in body) |
| Tab 4.2 | Bias deltas | Native Word from CSV | (in body) |

See `report/SCREENSHOTS_GUIDE.md` for capture steps and caption templates.

## Self-review checklist
- [ ] Word count 600–700.
- [ ] Benchmark table with 4+ models included.
- [ ] Bias table with 3+ strata included.
- [ ] Δ (delta) values explicitly reported.
- [ ] Every result gets at least one sentence of *interpretation* (why, not just what).
- [ ] Qualitative failure examples shown honestly.
- [ ] Every figure referenced in the body text at least once.
