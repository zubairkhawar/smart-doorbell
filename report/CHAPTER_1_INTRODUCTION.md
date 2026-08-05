# Chapter 1 — Introduction & Problem Analysis

**Word budget:** 400–500 words. **LO:** LO1.

> **Category B reminder.** The *prose* in your final `.docx` must be written by you. This file gives you the *structure* to fill.

## Purpose
Convince the reader that:
1. Doorstep object detection is a real problem worth solving.
2. Cloud-connected smart doorbells (Ring et al.) have documented harms.
3. Edge-based CV/DL is a defensible technical response.
4. Your project is worth the reader's time.

## Argument map — write in this order

### §1.1 Domain framing (~100 words)
- Doorstep parcels have become the dominant last-mile delivery target.
- Cite a statistic on porch piracy rates (UK Home Office data, or a US Package Theft Report).
- Doorbell cameras are the mass-market response.

### §1.2 Cloud-doorbell harms (~150 words)
- Always-on cameras streaming to vendor cloud.
- Ring–police partnerships (cite `aclu2020ring`).
- DV-survivor risk from shared cloud accounts (cite `freed2018stalkers`).
- Frame these as **specific**, **cited** harms — not vague "privacy is important" hand-waving.

### §1.3 Why CV + DL (~100 words)
- Object detection is the right computer-vision primitive here (bounding-box localisation + classification).
- Modern one-stage detectors run in real time on modest hardware.
- Reference the module topics that support this claim.

### §1.4 Thesis statement (~50 words)
- One sentence, high on the page: *"This project designs, implements, and evaluates a privacy-preserving smart doorbell using edge YOLOv8 inference, and argues that this architecture is technically viable and ethically superior to cloud alternatives at a quantifiable cost."*
- Then explicitly list what you WILL and will NOT do (e.g. no face rec).

### §1.5 Contribution & report structure (~100 words)
- 3 sentences summarising each subsequent chapter.

## Citation checklist for this chapter
- [ ] `aclu2020ring` — Ring/police controversy.
- [ ] `freed2018stalkers` — DV survivor risk.
- [ ] One credible source for porch-theft statistics (Home Office, ONS, or peer-reviewed criminology paper).
- [ ] `redmon2018yolov3` or `ultralytics2023yolov8` — first mention of YOLO.

## Common pitfalls (Merit ceiling triggers)
- ❌ "Smart doorbells are becoming popular" — no citation, no critical framing.
- ❌ "Deep learning is powerful" — vague; state which sub-technique you use and why.
- ❌ No thesis statement in Ch. 1 — reader has no compass for Ch. 2–6.
- ❌ Ethics dropped in Ch. 5 only — you must foreshadow them here.

## Self-review checklist before moving on
- [ ] Word count in target range (400–500).
- [ ] Every claim is either cited or trivially true.
- [ ] Thesis statement is one sentence, visible.
- [ ] Cited at least 3 sources.
- [ ] No AI-generated prose remains.
