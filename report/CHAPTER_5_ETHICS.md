# Chapter 5 — Ethical, Sustainability & Professional Reflection

**Word budget:** 500–600 words. **LO:** LO3.

> **The single biggest Distinction lever.** Most students hand-wave ethics.
> Anchor every claim in a specific citation or a specific measured result
> from your Chapter 4.

## Purpose
Reflect *critically* on ethical, sustainability, and professional
considerations, grounded in real frameworks, cited literature, and your own
project's numbers.

## Argument map

### §5.1 Privacy: GDPR Art. 25 and data minimisation (~90 words)
- State GDPR Article 25 in your own words (privacy by design / by default).
- Argue your architecture *operationalises* it: no upload = no processing = no data-subject rights request needed.
- Contrast: Ring's cloud model requires DPIA, retention policy, breach notification pipeline.
- Cite `ico_cctv_2022` for the UK Information Commissioner's guidance on domestic CCTV.
- **Figure 5.1** — `report/figures/ch5_ethics/fig_5_1_data_flow_contrast.png` (cloud vs edge data-flow diagram — draw.io).
- **Figure 5.2** — `report/figures/ch5_ethics/fig_5_2_no_network_egress.png` (Activity Monitor showing zero bytes sent by the detection process — empirical proof of the design claim).

### §5.2 Surveillance capitalism & the Ring case (~90 words)
- Cite `gilliard2020luxury` on "luxury surveillance."
- Cite `aclu2020ring` on Ring–police partnerships.
- Frame Ring as a **case study of failure modes** your project avoids.
- Cite `zuboff2019surveillance` for the meta-argument on behavioural-surplus extraction.

### §5.3 Intimate-partner surveillance risk (~80 words)
- Cite `freed2018stalkers`.
- Cloud smart-doorbell accounts are documented attack vectors in intimate-partner abuse cases.
- Argue that on-device inference removes the shared-account attack surface entirely.
- **Novelty for your report** — few student projects surface this angle.

### §5.4 Fairness / bias (~100 words)
- Reference the Δ mAP numbers from your Chapter 4.
- Cite `wilson2019predictive` and `buolamwini2018gendershades` for the wider pattern in computer vision.
- Discuss the deployment consequence: uneven performance across demographics means uneven service quality.
- Discuss the mitigation you *did* try (bias evaluation) and the ones you didn't (rebalanced training set, targeted augmentation).

### §5.5 Explainability & accountability (~50 words)
- YOLO bounding boxes are not interpretable in the causal sense.
- Grad-CAM overlays as a future mitigation.
- Accountability: local logs are auditable by the resident, not by a vendor.

### §5.6 Sustainability & environmental impact (~90 words)
- Bandwidth avoided: ~200 MB/hr per camera (rough estimate from Ring's own documented streaming bitrates).
- Cite `strubell2019energy` and `patterson2021carbon` for the framing of AI carbon costs.
- On-device inference amortises cost across camera lifetime instead of continuous cloud spend.
- Honest caveat: edge chips are still manufactured — full LCA is out of scope.

### §5.7 Regulation & professional standards (~80 words)
- EU AI Act (cite `eu_ai_act_2024`): position your system as **limited-risk** *because* you deliberately excluded face recognition.
- If face rec were added, it would jump to high-risk with conformity-assessment obligations.
- BCS Code of Conduct: map two clauses (Public Interest, Professional Competence) to specific design decisions in your project.

### §5.8 Wider societal implications (~30 words)
- Two-sentence forward look: what would happen if this architecture became a standard for consumer CV IoT?

## Citation checklist
- [ ] `ico_cctv_2022`
- [ ] `gilliard2020luxury`
- [ ] `aclu2020ring`
- [ ] `zuboff2019surveillance`
- [ ] `freed2018stalkers`
- [ ] `wilson2019predictive`
- [ ] `buolamwini2018gendershades`
- [ ] `strubell2019energy`
- [ ] `patterson2021carbon`
- [ ] `eu_ai_act_2024`
- [ ] `oneil2016weapons` (optional, for the fairness paragraph)

You'll cite ~10 refs in this chapter alone. Good.

## Common pitfalls (Distinction blockers)
- ❌ Generic "privacy is important" language with no citation.
- ❌ Listing ethics topics without anchoring them to *your* project's specifics.
- ❌ Not linking to Chapter 4's bias numbers.
- ❌ Not naming EU AI Act, GDPR, or ICO — postgraduate readers expect them.
- ❌ Sustainability as an afterthought rather than a quantified claim.

## Figures in this chapter
| ID | Content | Source | File |
|---|---|---|---|
| Fig 5.1 | Cloud vs edge data-flow contrast | draw.io | `figures/ch5_ethics/fig_5_1_data_flow_contrast.png` |
| Fig 5.2 | Zero network egress proof | Activity Monitor screenshot | `figures/ch5_ethics/fig_5_2_no_network_egress.png` |

See `report/SCREENSHOTS_GUIDE.md` for capture steps and caption templates.

## Self-review checklist
- [ ] Word count 500–600.
- [ ] Every subsection cites at least one authoritative source.
- [ ] Your own bias numbers referenced explicitly.
- [ ] EU AI Act positioning stated.
- [ ] BCS or ACM Code of Conduct clause referenced.
- [ ] Reads as *reflection*, not description.
- [ ] Zero-network-egress figure included (Fig 5.2) — empirical evidence for the privacy claim.
