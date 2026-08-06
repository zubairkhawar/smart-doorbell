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
FIG_DIR_CH5 = PROJECT_ROOT / "report" / "figures" / "ch5_ethics"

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


def main() -> None:
    make_system_architecture(FIG_DIR_CH3 / "fig_3_1_system_architecture.png")
    make_training_config_panel(FIG_DIR_CH3 / "fig_3_3_training_config.png")
    make_data_flow_contrast(FIG_DIR_CH5 / "fig_5_1_data_flow_contrast.png")


if __name__ == "__main__":
    main()
