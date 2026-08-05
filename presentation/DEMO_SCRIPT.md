# 5-minute demo script — word-for-word

**Purpose.** Rehearse this at least twice with a stopwatch. Bring:
- Laptop with `.venv` activated and `models/yolov8n_doorbell.pt` present
- Cardboard box (small, plain — for the package demo)
- Backup: pre-recorded `presentation/demo_backup.mp4` open in a media player, ready to play if live demo fails

---

## Pre-demo checklist (do this WHILE Slide 15 is up)

- [ ] `cd ~/Desktop/smart-doorbell && source .venv/bin/activate`
- [ ] `python src/detect_live.py --size n` — window opens, webcam feed visible, FPS overlay showing
- [ ] Trigger yourself in front of the camera once — confirm bounding box appears
- [ ] `rm logs/events.csv` (or press `r` in the app) — clean starting state
- [ ] Move laptop to face you; move cardboard box out of frame; keep it within reach
- [ ] Open Activity Monitor or `nettop` in a background terminal to show zero cloud traffic later

---

## 0:00 — 0:45  |  Setup & framing (45s)

**On screen.** Terminal window + live-detection window side-by-side.

> "Everything you see now is running locally on this laptop. There is no network endpoint, no cloud API, no account. The webcam feed goes into YOLOv8n, gets a bounding box drawn, and either the pixels stay on this machine or they don't leave at all — that's the design decision at the heart of the project."

Point at the "LOCAL INFERENCE — NO CLOUD UPLOAD" badge in the corner.

> "I'm going to trigger three detections, swap models mid-demo, then show you the local event log."

---

## 0:45 — 1:45  |  Person detection (60s)

Walk into frame. Wait until the green bounding box appears.

> "Green box, class 'person', confidence around 0.9. That triggered a local event: no upload, just a row appended to a CSV on this machine."

Point at the "events: 1" counter on the overlay, or bring the terminal forward and `tail -n 1 logs/events.csv`.

> "Notice the FPS counter — roughly 25 to 30 on CPU for the nano model. That's real-time on a low-powered device."

Walk out of frame. Come back. Note the deduplication.

> "The system dedupes alerts within a 5-second window so you don't get spammed."

---

## 1:45 — 2:45  |  Package detection (60s)

Hold up the cardboard box, place it in front of the webcam.

> "Now a package. Green box, class 'package', similar confidence."

Wait for detection.

> "In a real deployment this would trigger a phone notification or turn on a porch light via Matter or HomeKit — none of that requires cloud video."

Now the **honest failure case**. Hold up something ambiguous — a book, a laptop bag.

> "This is a book. The model gives it low confidence — sometimes it misfires on box-shaped objects. That's a real limitation, discussed in Chapter 4 of the report, and something a larger package dataset would improve."

---

## 2:45 — 3:45  |  Architecture comparison — swap model live (60s)

Press `s` in the detection window to load YOLOv8s.

> "I'm now switching to YOLOv8s — the small variant. Watch the FPS."

Point at the drop in FPS.

> "FPS drops from around 28 to around 14. The mAP improves slightly, but the latency almost doubles. This is the edge-vs-cloud tradeoff I quantify in the benchmark table on slide 8."

Press `m` to load YOLOv8m.

> "YOLOv8m — now down to around 6 FPS on CPU. This model is cloud-scale, not edge-viable. That's the argument my report makes."

Press `n` to return to nano for the wrap.

---

## 3:45 — 4:30  |  Event log + privacy claim (45s)

Switch to the terminal.

```bash
column -s, -t logs/events.csv | tail -n 6
```

> "Here's the event log. Every detection is timestamped, class-labelled, model-tagged. This file lives on my disk — it's not synced anywhere."

Switch to the network monitor terminal.

> "And here's Activity Monitor showing my Python process — zero bytes uploaded during the demo. Compare that to a Ring doorbell, which uploads roughly 200 MB per hour of continuous video."

---

## 4:30 — 5:00  |  Wrap + segue to Q&A (30s)

> "So the picture is: I can run a real-time person and package detector on-device, with acceptable accuracy loss versus a cloud-scale model, and materially better privacy, bandwidth, and — arguably — sustainability. Chapter 5 of the report grounds those claims in GDPR Article 25, the EU AI Act, and the surveillance literature. I'm happy to take questions."

Return to the last slide (Q&A).

---

## If the demo breaks

**Say clearly and without panic:**

> "The live demo isn't cooperating — I've recorded the exact same walkthrough, let me play that."

Play `presentation/demo_backup.mp4`. Narrate over the top using the same script.

**Recording the backup.** Before the presentation, run:

```bash
python src/detect_video.py --video <recording.mp4> --size n --save presentation/demo_backup.mp4
```

Or use QuickTime → File → New Screen Recording to capture the live-detection window while you rehearse.

---

## Post-demo mental notes

- If they ask a hard question you don't know: *"That's a good question — my honest answer is I haven't tested that; my Chapter 6 lists it as future work. My intuition is [X] because [Y]."* Never bluff.
- If they push on ethics: refer to specific reference names, not vague "privacy is important" language. "Freed et al. 2018 documents this specifically — cloud accounts as an intimate-partner-abuse attack vector."
