"""Generate Figure 3.1 (system architecture) and Figure 5.1 (data-flow contrast).

Produces publication-quality PNGs using matplotlib patches. Saves to:
    report/figures/ch3_method/fig_3_1_system_architecture.png
    report/figures/ch5_ethics/fig_5_1_data_flow_contrast.png

Run:
    python src/make_diagrams.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.config import PROJECT_ROOT

FIG_DIR_CH3 = PROJECT_ROOT / "report" / "figures" / "ch3_method"
FIG_DIR_CH4 = PROJECT_ROOT / "report" / "figures" / "ch4_eval"
FIG_DIR_CH5 = PROJECT_ROOT / "report" / "figures" / "ch5_ethics"
FIG_DIR_APP = PROJECT_ROOT / "report" / "figures" / "appendix_demo"

BOX_STYLE = dict(boxstyle="round,pad=0.6", linewidth=1.4)
ARROW_STYLE = dict(arrowstyle="-|>", mutation_scale=18, linewidth=1.6, color="#333")


def _add_box(ax, xy, w, h, text, face="#EEF3FA", edge="#3A5A80", text_color="#111"):
    x, y = xy
    box = FancyBboxPatch((x, y), w, h, facecolor=face, edgecolor=edge, **BOX_STYLE)
    ax.add_patch(box)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=9.5, color=text_color, wrap=True)


def _arrow(ax, start, end, colour="#333"):
    a = FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=18,
                        linewidth=1.6, color=colour)
    ax.add_patch(a)


def make_system_architecture(out: Path) -> None:
    """Fig 3.1 — end-to-end architecture, single row, no cloud."""
    fig, ax = plt.subplots(figsize=(11, 3.6))
    ax.set_xlim(0, 22)
    ax.set_ylim(0, 6)
    ax.axis("off")

    # Boxes: camera -> preprocess -> YOLOv8 -> post-process -> alert + log
    boxes = [
        (0.5, 2.1, 3.0, 1.8, "Webcam\n(1280x720)", "#EEF3FA", "#3A5A80"),
        (4.2, 2.1, 3.0, 1.8, "Preprocess\nletterbox 640", "#EEF3FA", "#3A5A80"),
        (7.9, 2.1, 3.4, 1.8, "YOLOv8n\nedge inference\n(MPS / CPU)", "#DCEAF7", "#1E4B7A"),
        (12.0, 2.1, 3.4, 1.8, "Post-process\nNMS + dedup", "#EEF3FA", "#3A5A80"),
        (16.1, 4.0, 5.4, 1.6, "Local CSV log\nlogs/events.csv", "#E8F4EA", "#3A6B4A"),
        (16.1, 0.6, 5.4, 1.6, "Desktop notification\n(plyer, local only)", "#E8F4EA", "#3A6B4A"),
    ]
    for x, y, w, h, text, fc, ec in boxes:
        _add_box(ax, (x, y), w, h, text, face=fc, edge=ec)

    # Arrows connecting the pipeline
    _arrow(ax, (3.5, 3.0), (4.2, 3.0))
    _arrow(ax, (7.2, 3.0), (7.9, 3.0))
    _arrow(ax, (11.3, 3.0), (12.0, 3.0))
    _arrow(ax, (15.4, 3.4), (16.1, 4.4))   # up to CSV log
    _arrow(ax, (15.4, 2.6), (16.1, 1.4))   # down to notification

    # "No cloud egress" barrier
    ax.axvline(x=21.9, ymin=0.05, ymax=0.95, color="#B23A3A", linewidth=2.2,
               linestyle="--")
    ax.text(21.9, 5.6, "no cloud egress", ha="right", va="top",
            fontsize=9, color="#B23A3A", fontweight="bold")

    ax.set_title("Figure 3.1 — Smart Doorbell system architecture (all inference on-device)",
                 fontsize=11, pad=12)
    plt.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"[fig] wrote {out}")


def make_data_flow_contrast(out: Path) -> None:
    """Fig 5.1 — cloud (Ring-style) vs edge (this project) side-by-side."""
    fig, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(14, 6.5))

    # --- LEFT: cloud-connected doorbell (Ring-style) ---
    ax_l.set_xlim(0, 12)
    ax_l.set_ylim(0, 12)
    ax_l.axis("off")
    ax_l.set_title("Cloud-connected doorbell  (Ring-style)",
                   fontsize=12, color="#B23A3A", pad=8, fontweight="bold")

    _add_box(ax_l, (0.5, 6.2), 2.8, 1.6, "Camera\n(24/7 stream)", "#F4E1E1", "#B23A3A")
    _add_box(ax_l, (4.4, 6.2), 3.0, 1.6, "Vendor cloud\n(video store)", "#F4E1E1", "#B23A3A")
    _add_box(ax_l, (8.5, 9.0), 3.0, 1.6, "Resident\napp", "#F4E1E1", "#B23A3A")
    _add_box(ax_l, (8.5, 6.2), 3.0, 1.6, "Law enforcement /\nsubpoena access", "#F4E1E1", "#B23A3A")
    _add_box(ax_l, (8.5, 3.4), 3.0, 1.6, "Vendor analytics /\ndata brokers", "#F4E1E1", "#B23A3A")

    for start, end in [
        ((3.3, 7.0), (4.4, 7.0)),
        ((7.4, 7.5), (8.5, 9.4)),
        ((7.4, 7.0), (8.5, 7.0)),
        ((7.4, 6.5), (8.5, 4.4)),
    ]:
        _arrow(ax_l, start, end, colour="#B23A3A")

    ax_l.text(6.0, 1.5,
              "Data lives off-device.\nGDPR Art. 25 not operationalised.\n"
              "Attack surface for DV survivors\n(Freed et al., 2018).",
              ha="center", va="center", fontsize=9.5, color="#B23A3A",
              style="italic")

    # --- RIGHT: on-device edge (this project) ---
    ax_r.set_xlim(0, 12)
    ax_r.set_ylim(0, 12)
    ax_r.axis("off")
    ax_r.set_title("On-device edge doorbell  (this project)",
                   fontsize=12, color="#3A6B4A", pad=8, fontweight="bold")

    # Airlock enclosure — drawn FIRST so boxes sit on top of it
    airlock = mpatches.FancyBboxPatch((0.2, 3.0), 11.6, 6.2,
                                      boxstyle="round,pad=0.3",
                                      linewidth=2.0, linestyle="--",
                                      facecolor="#F5FBF6", edgecolor="#3A6B4A")
    ax_r.add_patch(airlock)
    ax_r.text(11.4, 8.9, "airlock: nothing leaves the device",
              ha="right", va="center", fontsize=9.5, color="#3A6B4A",
              fontweight="bold", style="italic")

    _add_box(ax_r, (0.8, 5.7), 2.8, 1.6, "Camera", "#E8F4EA", "#3A6B4A")
    _add_box(ax_r, (4.6, 5.7), 3.0, 1.6, "YOLOv8n\non-device", "#E8F4EA", "#3A6B4A")
    _add_box(ax_r, (8.5, 6.9), 3.0, 1.6, "Local CSV log", "#E8F4EA", "#3A6B4A")
    _add_box(ax_r, (8.5, 4.3), 3.0, 1.6, "Local notification", "#E8F4EA", "#3A6B4A")

    for start, end in [
        ((3.6, 6.5), (4.6, 6.5)),
        ((7.6, 6.7), (8.5, 7.4)),
        ((7.6, 6.3), (8.5, 5.3)),
    ]:
        _arrow(ax_r, start, end, colour="#3A6B4A")

    ax_r.text(6.0, 1.5,
              "Privacy by design (GDPR Art. 25).\nEU AI Act limited-risk.\n"
              "No shared cloud account —\nno DV attack surface.",
              ha="center", va="center", fontsize=9.5, color="#3A6B4A",
              style="italic")

    plt.suptitle("Figure 5.1 — Data-flow contrast: cloud vs on-device architectures",
                 fontsize=13, y=1.02, fontweight="bold")
    plt.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"[fig] wrote {out}")


def make_training_config_panel(out: Path) -> None:
    """Fig 3.3 — training-config text panel rendered from Ultralytics args.yaml.

    Beats screenshotting a terminal — deterministic output, no zsh line-break woes.
    """
    args_path = PROJECT_ROOT / "runs" / "doorbell" / "yolov8n" / "args.yaml"
    if not args_path.exists():
        print(f"[skip] {args_path} not found — start training first")
        return

    core_keys = [
        "task", "mode", "model", "data", "epochs", "patience", "batch",
        "imgsz", "cache", "device", "workers", "pretrained", "optimizer",
        "seed", "deterministic", "cos_lr", "close_mosaic", "amp",
    ]
    hp_keys = [
        "lr0", "lrf", "momentum", "weight_decay",
        "warmup_epochs", "warmup_momentum", "warmup_bias_lr",
        "box", "cls", "dfl",
    ]
    aug_keys = [
        "hsv_h", "hsv_s", "hsv_v", "degrees", "translate", "scale",
        "fliplr", "mosaic", "mixup", "copy_paste",
    ]

    import yaml
    with open(args_path) as f:
        args = yaml.safe_load(f)

    def _fmt_block(title, keys):
        rows = []
        rows.append(f"  {title}")
        rows.append(f"  {'-' * (len(title))}")
        for k in keys:
            v = args.get(k, "-")
            if isinstance(v, str) and len(v) > 55:
                v = "…" + v[-53:]
            rows.append(f"  {k:<18} {v}")
        return "\n".join(rows)

    text = "\n\n".join([
        _fmt_block("Core training config", core_keys),
        _fmt_block("Optimizer / LR schedule / loss weights", hp_keys),
        _fmt_block("Data augmentation", aug_keys),
    ])

    fig, ax = plt.subplots(figsize=(9.5, 10.5))
    ax.axis("off")
    ax.text(0.02, 0.98, text, family="monospace", fontsize=10.5,
            va="top", ha="left", color="#111")
    ax.text(0.5, 1.02, "Figure 3.3 — YOLOv8n fine-tuning configuration",
            fontsize=12, fontweight="bold", ha="center", va="bottom",
            transform=ax.transAxes)
    for spine in ax.spines.values():
        spine.set_visible(False)

    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"[fig] wrote {out}")


def make_benchmark_bars(out: Path) -> None:
    """Fig 4.4 — grouped bar chart from results/benchmark_results.csv."""
    import pandas as pd

    csv = PROJECT_ROOT / "results" / "benchmark_results.csv"
    if not csv.exists():
        print(f"[skip] {csv} not found — run src/benchmark.py first")
        return
    df = pd.read_csv(csv)

    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
    colours = ["#3A5A80", "#5A7DAA", "#8FA9C7", "#B23A3A"]

    # Latency (CPU)
    axes[0].bar(df["model"], df["latency_cpu_ms"], color=colours[:len(df)])
    axes[0].set_title("CPU latency (ms) — lower is better")
    axes[0].set_ylabel("ms per inference")
    axes[0].tick_params(axis="x", rotation=25)

    # Params vs size
    axes[1].bar(df["model"], df["params_M"], color=colours[:len(df)])
    axes[1].set_title("Model size (M params) — lower is better")
    axes[1].set_ylabel("parameters (millions)")
    axes[1].tick_params(axis="x", rotation=25)

    # mAP (skips NaN — pretrained rows blank)
    if df["mAP50"].notna().any():
        axes[2].bar(df["model"], df["mAP50"], color=colours[:len(df)])
        axes[2].set_title("mAP@0.5 — higher is better")
        axes[2].set_ylabel("mAP@0.5")
        axes[2].set_ylim(0, 1)
    else:
        axes[2].text(0.5, 0.5,
                     "mAP@0.5 requires\nfine-tuned weights\n(run after training)",
                     ha="center", va="center", fontsize=10,
                     color="#666", transform=axes[2].transAxes)
        axes[2].set_title("mAP@0.5")
        axes[2].set_xticks([])
        axes[2].set_yticks([])
    axes[2].tick_params(axis="x", rotation=25)

    plt.suptitle("Figure 4.4 — Benchmark comparison across detector variants",
                 fontsize=12, fontweight="bold", y=1.02)
    plt.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"[fig] wrote {out}")


def make_qualitative_grid(out: Path) -> None:
    """Fig 4.6 — 2x3 grid of YOLO inference on test-set images (or fallbacks)."""
    from ultralytics import YOLO

    trained = PROJECT_ROOT / "models" / "yolov8n_doorbell.pt"
    model_path = trained if trained.exists() else "yolov8n.pt"
    print(f"[fig 4.6] using model: {model_path}")
    model = YOLO(str(model_path))

    # Pick 6 images: prefer test split, fall back to sample images.
    test_dir = PROJECT_ROOT / "data" / "processed" / "test" / "images"
    candidates = sorted(test_dir.glob("*.jpg"))[:60] if test_dir.exists() else []
    if len(candidates) < 6:
        fallback = PROJECT_ROOT / "data" / "raw"
        candidates += sorted(fallback.glob("*.jpg"))
    if len(candidates) < 6:
        # As a last resort, run on the ultralytics sample images.
        candidates += [Path(p) for p in [
            ".venv/lib/python3.13/site-packages/ultralytics/assets/bus.jpg",
            ".venv/lib/python3.13/site-packages/ultralytics/assets/zidane.jpg",
        ]]

    # Try to get a mix of person + package images by stride-sampling.
    import random
    random.seed(42)
    if len(candidates) > 6:
        candidates = random.sample(candidates, 6)
    candidates = candidates[:6]

    import cv2
    fig, axes = plt.subplots(2, 3, figsize=(13, 8))
    axes_flat = axes.flatten()
    for i, img_path in enumerate(candidates):
        if not img_path.exists():
            axes_flat[i].axis("off")
            continue
        results = model.predict(source=str(img_path), conf=0.25,
                                 iou=0.5, verbose=False, save=False)
        r = results[0]
        annotated = r.plot()
        annotated_rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)

        axes_flat[i].imshow(annotated_rgb)
        axes_flat[i].axis("off")

        n_det = len(r.boxes)
        classes = sorted({r.names[int(b.cls)] for b in r.boxes})
        caption = f"({chr(97 + i)}) {n_det} detections: {', '.join(classes) if classes else 'none'}"
        axes_flat[i].set_title(caption, fontsize=9.5)

    plt.suptitle("Figure 4.6 — Qualitative detection examples (2x3 grid)",
                 fontsize=12, fontweight="bold", y=1.00)
    plt.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"[fig] wrote {out}")


def make_event_log_render(out: Path) -> None:
    """Fig A.4 — nicely styled table of the latest event log rows."""
    import pandas as pd

    log = PROJECT_ROOT / "logs" / "events.csv"
    if not log.exists() or log.stat().st_size == 0:
        print(f"[skip] {log} empty — run detect_live.py first")
        return
    df = pd.read_csv(log)
    if df.empty:
        print(f"[skip] {log} has no rows")
        return

    # Keep the last 15 rows for readability.
    df_show = df.tail(15).copy()
    # Format numeric bbox columns for compact display.
    for c in ("bbox_x", "bbox_y", "bbox_w", "bbox_h"):
        if c in df_show.columns:
            df_show[c] = df_show[c].astype(int)
    if "confidence" in df_show.columns:
        df_show["confidence"] = df_show["confidence"].map(lambda v: f"{float(v):.2f}")

    fig, ax = plt.subplots(figsize=(12, max(3.5, 0.32 * len(df_show) + 1.5)))
    ax.axis("off")

    tab = ax.table(
        cellText=df_show.values.tolist(),
        colLabels=df_show.columns.tolist(),
        cellLoc="left",
        colLoc="left",
        loc="upper center",
    )
    tab.auto_set_font_size(False)
    tab.set_fontsize(9)
    tab.scale(1, 1.35)

    # Style header row.
    for col_idx in range(len(df_show.columns)):
        cell = tab[(0, col_idx)]
        cell.set_facecolor("#3A5A80")
        cell.set_text_props(color="white", fontweight="bold")

    ax.set_title(
        f"Figure A.4 — Local event log ({len(df)} events total; showing last {len(df_show)})",
        fontsize=12, fontweight="bold", pad=12,
    )
    plt.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"[fig] wrote {out}")


def make_training_terminal(out: Path) -> None:
    """Fig A.6 — snapshot of the training log rendered as a terminal panel."""
    import re

    log = PROJECT_ROOT / "logs" / "train_n.log"
    if not log.exists():
        print(f"[skip] {log} missing")
        return

    raw = log.read_text(errors="ignore")
    # Strip ANSI escape codes and carriage-return progress-bar spam.
    ansi = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
    raw = ansi.sub("", raw).replace("\r", "\n")
    lines = [ln for ln in raw.splitlines() if ln.strip()]

    # Slice: keep the model summary block + first epoch header + latest 8 epoch lines
    interesting = []
    for i, ln in enumerate(lines):
        if "layers" in ln or "parameters" in ln or "Transferred" in ln or "GFLOPs" in ln:
            interesting.append(ln[:110])
    interesting.append("")
    # Grab the most recent 12 epoch progress lines (contain the "Epoch" table columns).
    epoch_lines = [ln for ln in lines
                   if re.search(r"^\s*\d+/\d+\s+\d", ln) and "640" in ln]
    interesting.append("Latest training progress (most recent iterations):")
    interesting.append("Epoch     GPU_mem   box_loss   cls_loss   dfl_loss   Instances   Size")
    for ln in epoch_lines[-12:]:
        interesting.append(ln[:110])

    text = "\n".join(interesting)

    # Render as monospaced panel with a dark terminal look.
    line_count = len(text.splitlines())
    fig, ax = plt.subplots(figsize=(12, max(4, 0.28 * line_count + 1)))
    ax.set_facecolor("#0f1418")
    fig.patch.set_facecolor("#0f1418")
    ax.axis("off")
    ax.text(0.02, 0.98, text, family="monospace", fontsize=10,
            va="top", ha="left", color="#c9d1d9")
    ax.text(0.5, 1.03, "Figure A.6 — YOLOv8n training terminal (MPS backend, epoch progress)",
            fontsize=12, fontweight="bold", ha="center", va="bottom",
            color="#e6edf3", transform=ax.transAxes)

    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, dpi=200, bbox_inches="tight",
                facecolor="#0f1418", edgecolor="#0f1418")
    plt.close()
    print(f"[fig] wrote {out}")


def make_dataset_composition(out: Path) -> None:
    """Fig 3.2 — class-balance + bbox-area distribution from the processed splits."""
    import pandas as pd
    from src.config import CLASS_NAMES, PROCESSED_DIR

    rows = []
    for split in ("train", "val", "test"):
        lbl_dir = PROCESSED_DIR / split / "labels"
        if not lbl_dir.exists():
            continue
        for lbl in lbl_dir.glob("*.txt"):
            for line in lbl.read_text().strip().splitlines():
                parts = line.split()
                if len(parts) != 5:
                    continue
                cls_id, cx, cy, w, h = parts
                rows.append({
                    "split": split,
                    "class": CLASS_NAMES[int(cls_id)],
                    "area": float(w) * float(h),
                })
    if not rows:
        print(f"[skip] no labels found under {PROCESSED_DIR}")
        return
    df = pd.DataFrame(rows)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.5))

    # Left: class balance per split
    counts = df.groupby(["split", "class"]).size().unstack(fill_value=0)
    counts = counts.reindex(index=["train", "val", "test"])
    counts.plot(kind="bar", ax=ax1,
                color={"person": "#3A5A80", "package": "#3A6B4A"})
    ax1.set_title("Class balance across splits")
    ax1.set_ylabel("annotation count")
    ax1.set_xlabel("split")
    ax1.tick_params(axis="x", rotation=0)
    ax1.legend(title="class", loc="upper right")
    ax1.grid(axis="y", alpha=0.3)

    # Right: bbox area distribution (log y)
    import numpy as np
    for cls, colour in [("person", "#3A5A80"), ("package", "#3A6B4A")]:
        sub = df[df["class"] == cls]["area"]
        if not sub.empty:
            ax2.hist(sub, bins=60, alpha=0.55, label=cls, color=colour)
    ax2.set_title("Bounding-box area distribution")
    ax2.set_xlabel("normalised bbox area (fraction of image)")
    ax2.set_ylabel("count (log scale)")
    ax2.set_yscale("log")
    ax2.legend()
    ax2.grid(axis="y", alpha=0.3)

    # Annotate totals as a small caption line
    total = len(df)
    per_class = df["class"].value_counts().to_dict()
    caption = (f"Total annotations: {total:,}  "
               f"|  person: {per_class.get('person', 0):,}"
               f"  |  package: {per_class.get('package', 0):,}")

    plt.suptitle(
        f"Figure 3.2 — Dataset composition ({caption})",
        fontsize=11.5, fontweight="bold", y=1.03,
    )
    plt.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"[fig] wrote {out}")


def main() -> None:
    make_system_architecture(FIG_DIR_CH3 / "fig_3_1_system_architecture.png")
    make_dataset_composition(FIG_DIR_CH3 / "fig_3_2_dataset_composition.png")
    make_training_config_panel(FIG_DIR_CH3 / "fig_3_3_training_config.png")
    make_data_flow_contrast(FIG_DIR_CH5 / "fig_5_1_data_flow_contrast.png")
    make_benchmark_bars(FIG_DIR_CH4 / "fig_4_4_benchmark_bars.png")
    make_qualitative_grid(FIG_DIR_CH4 / "fig_4_6_qualitative_grid.png")
    make_event_log_render(FIG_DIR_APP / "fig_a_4_event_log.png")
    make_training_terminal(FIG_DIR_APP / "fig_a_6_training_terminal.png")


if __name__ == "__main__":
    main()
