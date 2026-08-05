# Report outline — AIN7402 portfolio

**Total budget:** 3,500 words (±10%) excluding refs/figures/tables/appendices/code.

## Thesis
On-device edge inference using YOLOv8 is a technically viable and ethically
superior alternative to cloud-connected smart doorbells (e.g. Ring), at a
quantifiable accuracy/latency cost.

## Preliminary pages
- [ ] Title page (module, code, project title, name, ID, tutor, date, word count)
- [ ] Abstract (150–250 words)
- [ ] Keywords (4–6)
- [ ] Table of Contents
- [ ] List of Figures
- [ ] List of Tables

## Chapter 1 — Introduction & Problem Analysis (400–500 words) [LO1]
- Domain: smart doorbells, porch piracy, always-on cameras.
- Problem statement + input/output specification.
- Why CV + DL solve this.
- Real-world impact: privacy, DV survivors, low-bandwidth areas.
- Thesis stated explicitly.
- **Refs to cite:** aclu2020ring, freed2018stalkers, plus a stat source for porch theft.

## Chapter 2 — Literature Review & Architectural Comparison (700–800 words) [LO1]
- One-stage vs two-stage detectors: Faster R-CNN → SSD → YOLO.
- YOLO evolution v3 → v8.
- Transformers (DETR): mention, justify NOT choosing (edge-unfriendly).
- Justify YOLOv8 for edge deployment.
- **Refs:** ren2015faster, liu2016ssd, howard2019mobilenetv3, redmon2018yolov3,
  ultralytics2023yolov8, terven2023yolo, carion2020detr.

## Chapter 3 — Methodology & Implementation (700–800 words) [LO2]
- Dataset construction (COCO person + Roboflow package).
- Preprocessing (letterbox 640, mosaic augmentation).
- Training config: optimizer, LR, epochs, batch, augmentation.
- System architecture diagram (figure).
- Edge deployment rationale (privacy by design).
- **Refs:** lin2014coco, bochkovskiy2020yolov4.

## Chapter 4 — Evaluation & Performance Analysis (600–700 words) [LO2]
- Benchmark table from `results/benchmark_results.csv`.
- Bias table from `results/bias_results.csv` — report the DELTAS.
- Interpret each result — why nano fails at night, why skin-tone delta persists.
- Confusion matrix, training curves, qualitative examples.
- Compare with published benchmarks (COCO leaderboard numbers).
- **Refs:** padilla2021survey, wilson2019predictive, buolamwini2018gendershades.

## Chapter 5 — Ethical, Sustainability & Professional Reflection (500–600 words) [LO3]
- Privacy: GDPR Art. 25 (privacy by design); on-device = compliant.
- Surveillance capitalism: Ring–police partnerships (ACLU report).
- DV-survivor risk: cloud accounts as attack surface.
- Fairness: reference your own bias deltas from Ch. 4.
- Explainability & accountability: Grad-CAM as future mitigation.
- Sustainability: bandwidth + energy savings vs cloud.
- Regulation: EU AI Act positioning (limited risk — no face rec).
- Professional standards: BCS Code of Conduct clauses.
- **Refs:** gilliard2020luxury, ico_cctv_2022, strubell2019energy, patterson2021carbon,
  eu_ai_act_2024, zuboff2019surveillance, oneil2016weapons.

## Chapter 6 — Conclusion & Future Work (250–300 words) [LO1, LO2, LO3]
- Summary of findings.
- Honest limitations.
- Future work: adversarial patches, federated learning, Matter/HomeKit integration.

## References
- 15–20 total.
- Min 4 refereed journals, 5 academic books.
- Harvard OR APA 7 — pick one, be consistent.

## Appendices (optional, do not count toward word budget)
- Source code listing (short excerpts).
- Full benchmark & bias tables.
- Extra qualitative examples grid.
- Hyperparameter settings.
- GAI declaration.

---

## Word budget tracker

| Chapter | Target | Actual |
|---|---|---|
| Ch 1 | 450 | |
| Ch 2 | 750 | |
| Ch 3 | 750 | |
| Ch 4 | 650 | |
| Ch 5 | 550 | |
| Ch 6 | 275 | |
| **Total** | **3,425** | |

## GAI declaration template (for end of report)

> Generative AI was used within Category B limits for this assessment. Specifically:
> - Structuring the report outline and clarifying difficult concepts.
> - Proofreading and language refinement.
> - Brainstorming architectural comparison axes.
> No AI-generated text was copied or paraphrased into the substantive content
> of this report. All critical analysis, interpretation, and design decisions
> are the author's own. All cited references were verified against original
> sources.
