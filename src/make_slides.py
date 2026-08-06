"""Generate a PowerPoint SCAFFOLD for the AIN7402 presentation.

Category B compliance: this produces a laid-out .pptx with slide titles,
figure placements, and placeholder markers for the student's own bullets.
It does NOT contain the substantive spoken content — the student fills
those in their own words.

Output: presentation/slides_scaffold.pptx

Run:
    python src/make_slides.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import PROJECT_ROOT

OUT_PATH = PROJECT_ROOT / "presentation" / "slides_scaffold.pptx"
FIG = PROJECT_ROOT / "report" / "figures"

# Brand-ish palette (matches make_diagrams.py)
COL_TITLE = RGBColor(0x1E, 0x4B, 0x7A)
COL_BODY = RGBColor(0x11, 0x11, 0x11)
COL_PLACEHOLDER = RGBColor(0xB2, 0x3A, 0x3A)
COL_KEY_CLAIM = RGBColor(0x3A, 0x6B, 0x4A)


def _add_title(slide, text: str, subtitle: str | None = None) -> None:
    slide.shapes.title.text = text
    p = slide.shapes.title.text_frame.paragraphs[0]
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = COL_TITLE
    if subtitle and len(slide.placeholders) > 1:
        try:
            slide.placeholders[1].text = subtitle
        except (KeyError, IndexError):
            pass


def _placeholder_box(slide, prompt: str, left=Inches(0.6), top=Inches(1.5),
                     width=Inches(9), height=Inches(4.5)) -> None:
    """A visible placeholder frame telling the student what to write."""
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0xFB, 0xF4, 0xF4)
    box.line.color.rgb = COL_PLACEHOLDER
    box.line.width = Pt(1.5)

    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.3)
    tf.margin_right = Inches(0.3)
    tf.margin_top = Inches(0.25)

    p = tf.paragraphs[0]
    p.text = "[ WRITE YOUR BULLETS HERE ]"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = COL_PLACEHOLDER
    p.alignment = PP_ALIGN.LEFT

    for line in prompt.strip().splitlines():
        para = tf.add_paragraph()
        para.text = line.strip()
        para.font.size = Pt(13)
        para.font.color.rgb = COL_BODY
        para.level = 1


def _key_claim(slide, claim: str, top=Inches(6.3)) -> None:
    """Small green banner reminding the student what the anchor line is."""
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), top, Inches(9), Inches(0.6))
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0xE8, 0xF4, 0xEA)
    box.line.color.rgb = COL_KEY_CLAIM
    tf = box.text_frame
    tf.margin_left = Inches(0.2)
    tf.margin_top = Inches(0.05)
    p = tf.paragraphs[0]
    p.text = f"KEY CLAIM (memorise + say aloud): {claim}"
    p.font.size = Pt(12)
    p.font.italic = True
    p.font.color.rgb = COL_KEY_CLAIM


def _speaker_note(slide, text: str) -> None:
    """Attach a speaker-note prompt for the student."""
    notes = slide.notes_slide.notes_text_frame
    notes.text = text


def _add_image_slide(prs, title, image_path: Path, claim: str, notes: str,
                     prompt: str, img_top=Inches(1.4), img_height=Inches(4.6)):
    slide = prs.slides.add_slide(prs.slide_layouts[5])  # title-only
    _add_title(slide, title)
    if image_path.exists():
        pic = slide.shapes.add_picture(str(image_path),
                                       left=Inches(0.6), top=img_top,
                                       height=img_height)
        # If wider than the slide, shrink
        if pic.width > Inches(9):
            ratio = Inches(9) / pic.width
            pic.width = Inches(9)
            pic.height = int(pic.height * ratio)
    else:
        # Fallback: draw a placeholder box saying which figure is missing
        _placeholder_box(slide, f"Missing figure: {image_path}", top=img_top)
    _key_claim(slide, claim)
    _speaker_note(slide, prompt + "\n\n[NOTES YOU WILL SAY OUT LOUD — WRITE IN YOUR OWN WORDS]\n\n" + notes)
    return slide


def _add_text_slide(prs, title, prompt: str, claim: str, notes: str):
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    _add_title(slide, title)
    _placeholder_box(slide, prompt)
    _key_claim(slide, claim)
    _speaker_note(slide, "[NOTES YOU WILL SAY OUT LOUD — WRITE IN YOUR OWN WORDS]\n\n" + notes)
    return slide


def build() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # --------- SLIDE 1 — Title ---------
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "Smart Doorbell — Privacy-Preserving Edge Object Detection"
    slide.shapes.title.text_frame.paragraphs[0].font.size = Pt(32)
    slide.shapes.title.text_frame.paragraphs[0].font.bold = True
    slide.shapes.title.text_frame.paragraphs[0].font.color.rgb = COL_TITLE
    sub = slide.placeholders[1]
    sub.text = ("[YOUR NAME]  |  Student ID: [YOUR ID]\n"
                "AIN7402 Computer Vision and Deep Learning  |  Tutor: Dr. Naveed Islam\n"
                "MSc Artificial Intelligence  |  Submitted: 06/08/2026")
    _speaker_note(slide,
        "[20 seconds]\n"
        "Introduce yourself briefly. Say the project title. State this is a "
        "computer-vision project for AIN7402 using YOLOv8 on-device.")

    # --------- SLIDE 2 — The problem ---------
    _add_text_slide(
        prs,
        title="The problem: porch piracy meets always-on surveillance",
        prompt=(
            "Bullet 1: state porch-piracy scale (cite a statistic — Home Office UK or a package theft report).\n"
            "Bullet 2: state Ring installed-base scale (short number).\n"
            "Bullet 3: reference ACLU 2020 — Ring–police partnerships as a documented harm.\n"
            "Bullet 4: reference Freed et al. 2018 — DV survivor risk from cloud accounts.\n"
            "Bullet 5: one-sentence gap: mainstream solution creates a NEW problem."
        ),
        claim="The mainstream solution creates a new problem.",
        notes=(
            "[60 seconds]\n"
            "Frame the tension. Don't just describe smart doorbells — describe the harms."
            " The examiner should feel there's a real gap by the time you leave this slide."
        ),
    )

    # --------- SLIDE 3 — Thesis ---------
    _add_text_slide(
        prs,
        title="Thesis",
        prompt=(
            "ONE SENTENCE, centred, large font. Say it slowly and pause after.\n"
            "\n"
            "Your thesis text goes in one large text box:\n"
            "\n"
            "'On-device edge inference using YOLOv8 is a technically viable and ethically\n"
            "superior alternative to cloud smart doorbells, at a quantifiable\n"
            "accuracy/latency cost.'\n"
            "\n"
            "(Or REWRITE this in your own words — but keep it a single defensible claim.)"
        ),
        claim="This is the sentence every subsequent slide justifies.",
        notes=(
            "[30 seconds]\n"
            "State the thesis at normal-slow pace. PAUSE for 2 seconds after."
            " Do not rush. This is the single most important sentence of the whole talk."
        ),
    )

    # --------- SLIDE 4 — Literature landscape ---------
    _add_text_slide(
        prs,
        title="Literature landscape: detector families",
        prompt=(
            "Insert a simple diagram (2-stage → 1-stage → Transformer):\n"
            "  R-CNN → Faster R-CNN → SSD → YOLOv3 → YOLOv8 → DETR\n"
            "Bullet 1: two-stage (Faster R-CNN, Ren 2015) — accurate but slow.\n"
            "Bullet 2: one-stage (SSD Liu 2016, YOLO Redmon 2018) — real-time capable.\n"
            "Bullet 3: transformers (DETR, Carion 2020) — accurate but heavy for edge.\n"
            "Bullet 4: cite Terven et al. 2023 survey for the YOLO family overview.\n"
            "Highlight YOLOv8 in colour."
        ),
        claim="For an edge use-case, one-stage detectors dominate the trade-off frontier.",
        notes=(
            "[60 seconds]\n"
            "Walk through the evolution left-to-right. Do not read the citations —"
            " just say the family names. Land on YOLOv8 as your choice."
        ),
    )

    # --------- SLIDE 5 — Why YOLOv8 ---------
    _add_text_slide(
        prs,
        title="Why YOLOv8n for edge deployment",
        prompt=(
            "Four short bullets, one line each:\n"
            "  • anchor-free head (simpler post-processing)\n"
            "  • smallest variant ~3 M params, ~6 MB weights\n"
            "  • native ONNX / TFLite / CoreML export (real edge path)\n"
            "  • active Ultralytics tooling (reproducibility)\n"
            "\n"
            "One-sentence justification tying to the doorbell requirements."
        ),
        claim="YOLOv8n is chosen because it hits the smallest edge-viable variant with modern architecture.",
        notes="[45 seconds]\nOne line per bullet. Do not linger.",
    )

    # --------- SLIDE 6 — System architecture ---------
    _add_image_slide(
        prs,
        title="System architecture (Fig 3.1)",
        image_path=FIG / "ch3_method" / "fig_3_1_system_architecture.png",
        claim="No component in this pipeline touches the network.",
        notes=(
            "[45 seconds]\n"
            "Walk left → right through the pipeline in 30s: camera, preprocess, YOLO, "
            "post-process, local alert. Then point at the 'no cloud egress' barrier and "
            "say that's the design choice, not an accident."
        ),
        prompt="",
    )

    # --------- SLIDE 7 — Dataset & training ---------
    _add_image_slide(
        prs,
        title="Dataset & training setup",
        image_path=FIG / "ch3_method" / "fig_3_2_dataset_composition.png",
        claim="Reproducible on modest consumer hardware — Apple Silicon M1 Pro, 5.5 hrs.",
        notes=(
            "[45 seconds]\n"
            "Summarise: 11,526 images (COCO person subset + 2 Roboflow package sets); "
            "50 epochs; batch 16; seed 42; MPS backend. Flag the 8:1 class imbalance HONESTLY."
        ),
        prompt="",
    )

    # --------- SLIDE 8 — Benchmark ---------
    _add_image_slide(
        prs,
        title="Benchmark results (Fig 4.4)",
        image_path=FIG / "ch4_eval" / "fig_4_4_benchmark_bars.png",
        claim="YOLOv8n fine-tuned hits the Pareto frontier: smallest, fastest, most accurate.",
        notes=(
            "[60 seconds]\n"
            "Read three headline numbers: mAP@0.5 = 0.81, MPS latency = 12.5 ms, size = 6 MB. "
            "Point at SSDLite bar — same param count, 3x slower. Point at YOLOv8m — heavier, "
            "not proportionally more accurate for this 2-class problem."
        ),
        prompt="",
    )

    # --------- SLIDE 9 — Bias / robustness ---------
    _add_image_slide(
        prs,
        title="Bias & robustness analysis (Distinction slide)",
        image_path=FIG / "ch4_eval" / "fig_4_1_training_curves.png",
        claim="Reporting only the average would hide real deployment consequences.",
        notes=(
            "[75 seconds — the Distinction slide]\n"
            "If you have bias eval done: report per-stratum mAP deltas across lighting/skin-tone/"
            "distance; cite Wilson 2019 and Buolamwini & Gebru 2018. If you skipped bias eval: "
            "use training curves + confusion matrix instead and reframe as 'convergence and "
            "class-level performance', but acknowledge bias as a Chapter-4 discussion point."
        ),
        prompt="",
    )

    # --------- SLIDE 10 — Qualitative examples ---------
    _add_image_slide(
        prs,
        title="Qualitative examples (Fig 4.6)",
        image_path=FIG / "ch4_eval" / "fig_4_6_qualitative_grid.png",
        claim="Model is strong but not infallible — failures are discussed in Chapter 4.",
        notes=(
            "[45 seconds]\n"
            "Point at 2 successes. Then explicitly acknowledge 1-2 failure cases. "
            "Being honest about failures earns marks; hiding them loses marks."
        ),
        prompt="",
    )

    # --------- SLIDE 11 — Privacy by design ---------
    _add_image_slide(
        prs,
        title="Privacy by design (Fig 5.1 / 5.2)",
        image_path=FIG / "ch5_ethics" / "fig_5_2_no_network_egress.png",
        claim="On-device isn't just a technical choice — it's regulatory alignment.",
        notes=(
            "[60 seconds]\n"
            "GDPR Article 25 (privacy by design). EU AI Act positions this as limited-risk "
            "because face recognition was deliberately excluded. The Activity Monitor screenshot "
            "is empirical proof — 0 bytes sent by the Python process during a live session."
        ),
        prompt="",
    )

    # --------- SLIDE 12 — Surveillance & DV risk ---------
    _add_image_slide(
        prs,
        title="Surveillance harms this architecture removes",
        image_path=FIG / "ch5_ethics" / "fig_5_1_data_flow_contrast.png",
        claim="For a DV survivor, an on-device doorbell is an attack surface eliminated.",
        notes=(
            "[60 seconds]\n"
            "Name three specific harms: (1) ACLU 2020 Ring–police partnerships, "
            "(2) Gilliard 'luxury surveillance', (3) Freed et al. 2018 intimate-partner "
            "surveillance. Each is documented literature — do not hand-wave."
        ),
        prompt="",
    )

    # --------- SLIDE 13 — Sustainability ---------
    _add_text_slide(
        prs,
        title="Sustainability",
        prompt=(
            "One large number in the middle of the slide, e.g.:\n"
            "  '0 bytes uploaded / hour   vs   ~200 MB / hour (Ring)'\n"
            "Bullets:\n"
            "  • bandwidth avoided per camera-hour\n"
            "  • cite Strubell 2019 / Patterson 2021 for AI carbon framing\n"
            "  • honest caveat: edge chips are still manufactured (LCA out of scope)"
        ),
        claim="The privacy story and the sustainability story are the same story.",
        notes="[45 seconds]\nOne bold number, then interpretation.",
    )

    # --------- SLIDE 14 — Limitations & future work ---------
    _add_text_slide(
        prs,
        title="Limitations & future work",
        prompt=(
            "Two-column layout.\n"
            "\n"
            "LEFT — Limitations:\n"
            "  • small package dataset with 8:1 class imbalance\n"
            "  • no adversarial robustness testing\n"
            "  • simulated edge (laptop) rather than Jetson / Coral hardware\n"
            "  • sustainability numbers are back-of-envelope\n"
            "\n"
            "RIGHT — Future work:\n"
            "  • adversarial patches (Thys 2019 style)\n"
            "  • federated learning for on-device improvement\n"
            "  • Matter / HomeKit integration\n"
            "  • larger curated package dataset\n"
            "  • full LCA with powermetrics on real edge hardware"
        ),
        claim="I know what I didn't test — here's the roadmap.",
        notes="[45 seconds]\nHonesty here scores. Don't downplay.",
    )

    # --------- SLIDE 15 — Thank you / Q&A ---------
    slide = prs.slides.add_slide(prs.slide_layouts[5])
    _add_title(slide, "Thank you  |  Live demo next")
    # Big URL text box
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(2.5), Inches(9), Inches(3))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Repository:  github.com/zubairkhawar/smart-doorbell"
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = COL_TITLE
    p.alignment = PP_ALIGN.CENTER
    for txt, sz in [
        ("", 10),
        ("[YOUR NAME]", 20),
        ("[YOUR EMAIL / CONTACT — optional]", 16),
        ("", 10),
        ("Moving straight into the 5-minute live demo …", 18),
    ]:
        para = tf.add_paragraph()
        para.text = txt
        para.font.size = Pt(sz)
        para.font.color.rgb = COL_BODY
        para.alignment = PP_ALIGN.CENTER
    _speaker_note(slide,
        "[15 seconds]\n"
        "'Thanks. I'll demo the system live now.' Move immediately into the demo. "
        "Q&A comes AFTER the demo. Follow presentation/DEMO_SCRIPT.md word-for-word.")

    # Save
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PATH))
    return OUT_PATH


if __name__ == "__main__":
    out = build()
    print(f"[done] wrote {out}")
    print(f"       size: {out.stat().st_size / 1024:.1f} KB")
    print("Open with: open " + str(out))
