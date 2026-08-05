# Presentation outline (10 minutes, 15 slides max)

Target: individual PowerPoint, 10 min presentation + 5 min live demo.
Weighting: **25% of module**.

**Rule of thumb.** ~40 seconds per slide. Keep bullets short — no more than
5 lines per slide. Every technical claim on a slide must be a claim you can
defend under Q&A.

---

## Slide 1 — Title
- Project title: *Smart Doorbell — Privacy-Preserving Edge Object Detection with YOLOv8*
- Your name, student ID, module code (AIN7402), tutor (Dr. Naveed Islam), date.
- One background image (webcam frame with bounding box).

**Time:** 20s.

## Slide 2 — The problem
- Porch piracy stat (US or UK — cite Home Office or Package Theft Report).
- Always-on doorbell cameras stream to cloud (Ring installed base stat).
- ACLU concern: Ring–police partnerships.
- One image: cloud-vs-edge architecture side-by-side icon.

**Time:** 60s. **Say aloud:** the concrete harm your project addresses.

## Slide 3 — Thesis / research question
- One sentence in a large font, centred.
- *"On-device edge inference is a viable and ethically superior alternative to cloud smart doorbells, at a quantifiable accuracy/latency cost."*

**Time:** 30s. **Pause** after saying it.

## Slide 4 — Literature landscape
- Diagram: R-CNN family → SSD family → YOLO family → DETR.
- Callouts: cite Ren 2015, Liu 2016, Redmon 2018, Carion 2020.
- Highlight YOLOv8 as your chosen model.

**Time:** 60s.

## Slide 5 — Why YOLOv8 for edge
- 4 bullets: single-stage, anchor-free, small variants (n/s/m/l/x), export to ONNX/TFLite.
- Cite Terven et al. 2023 (survey) + Ultralytics.

**Time:** 45s.

## Slide 6 — System architecture
- Diagram: camera → YOLO → post-process → local alert + CSV log.
- Highlight: **no cloud endpoint**. Data-flow arrows stop at the device.

**Time:** 45s.

## Slide 7 — Dataset & training
- Table: source, class, image count, licence.
- Training config: 50 epochs, imgsz=640, batch=16, Ultralytics defaults.
- Compute: Apple Silicon MPS (or state your hardware).

**Time:** 45s.

## Slide 8 — Benchmark results
- Table from `results/benchmark_results.csv`.
- Columns: model, params (M), size (MB), mAP@0.5, latency (ms), FPS.
- Highlight the row you deploy.

**Time:** 60s.

## Slide 9 — Bias / robustness deltas
- Bar chart: mAP@0.5 by lighting stratum (bright vs dim vs night).
- Bar chart: mAP@0.5 by skin-tone stratum.
- One-line finding: worst-case delta = X.XX.
- Cite Wilson et al. 2019, Buolamwini & Gebru 2018.

**Time:** 75s. **This is the Distinction slide** — take your time.

## Slide 10 — Qualitative examples
- 2×3 grid: 3 successes + 3 failures with captions.
- Being honest about failures scores marks.

**Time:** 45s.

## Slide 11 — Ethics: privacy by design
- GDPR Art. 25 → your design implements it.
- EU AI Act positioning: limited risk (no face rec).
- ICO CCTV code compliance.

**Time:** 60s.

## Slide 12 — Ethics: surveillance & DV survivor risk
- Chris Gilliard "luxury surveillance".
- Ring–police partnerships (ACLU 2020).
- Freed et al. 2018 on intimate-partner surveillance — your design removes this attack surface.

**Time:** 60s.

## Slide 13 — Sustainability
- Bandwidth saved vs cloud (~200 MB/hr per camera avoided).
- Back-of-envelope carbon estimate; cite Strubell 2019 / Patterson 2021.

**Time:** 45s.

## Slide 14 — Limitations & future work
- Honest list: night performance, small package dataset, no adversarial testing.
- Future: adversarial patches, federated learning, Matter/HomeKit integration.

**Time:** 45s.

## Slide 15 — Thank you / Q&A
- Repo URL: https://github.com/zubairkhawar/smart-doorbell
- Your contact details.

**Time:** 15s + Q&A.

---

## Slide-to-chapter mapping
| Slides | Report chapter |
|---|---|
| 1–3 | Ch 1 Introduction |
| 4–5 | Ch 2 Literature |
| 6–7 | Ch 3 Methodology |
| 8–10 | Ch 4 Evaluation |
| 11–13 | Ch 5 Ethics/Sustainability |
| 14 | Ch 6 Conclusion |

## Anticipated Q&A (rehearse each answer aloud)

| Question | Answer sketch |
|---|---|
| Why YOLOv8 over Faster R-CNN? | Two-stage, cloud-scale, slower — my benchmark shows XX ms vs YY ms. |
| Why not DETR? | Transformer overhead too high for edge; excellent accuracy but wrong tradeoff for battery-powered doorbell. |
| How did you measure bias? | Stratified test set by lighting + skin tone (FairFace subset); per-stratum mAP; reported deltas. |
| Isn't your project just Ring? | Opposite: Ring streams to cloud + police partnerships; mine never uploads, has no account, and cannot be subpoenaed. |
| Adversarial robustness? | Not tested — future work. I'd start with printed adversarial patches (Thys 2019 style). |
| What about false negatives? | For a doorbell, false neg on a package = missed delivery notification; low safety impact vs, say, medical. Discussed in Ch 4. |
| Why not use face recognition? | Deliberate — EU AI Act would push it to high-risk; ICO code would require DPIA; not needed for the doorbell task. |
| Energy claim — how did you measure? | Latency × params proxy; discussed as limitation in Ch 4; `powermetrics` on macOS as a check. |
| Small dataset — how do you know it generalises? | Cross-validated splits; but yes, limitation acknowledged. Roboflow package set is < 5k images. |
