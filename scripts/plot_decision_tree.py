#!/usr/bin/env python3
"""Render Figure 2 from the audited decision logic in reproducibility_decisions.md."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

plt.rcParams["svg.hashsalt"] = "lpa-sirna-decision-tree-v5"
plt.rcParams['svg.fonttype'] = 'none'
plt.rcParams['pdf.fonttype'] = 42
plt.rcParams["hatch.linewidth"] = 0.35

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

fig, ax = plt.subplots(figsize=(6.7, 7.6), dpi=300)
fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
fig.patch.set_facecolor("white")
ax.set_xlim(0, 6.7)
ax.set_ylim(0, 7.6)
ax.axis("off")

INK = "#171717"
NEUTRAL = "#f2f2f2"
TABLE = "#ffffff"
PLOT = "#eeeeee"
STOP = "#dedede"
LINE = "#444444"


def box(x, y, w, h, label, fill=NEUTRAL, size=9, weight="normal", hatch=None):
    patch = FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.025,rounding_size=0.055",
        linewidth=.8, edgecolor=LINE, facecolor=fill, hatch=hatch,
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
            color=INK, fontsize=size, fontweight=weight, linespacing=1.25,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.92, pad=2)
            if hatch else None)


def arrow(x0, y0, x1, y1, label=None, tx=None, ty=None):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>",
                                 mutation_scale=12, linewidth=1.25,
                                 color=LINE, connectionstyle="arc3,rad=0"))
    if label:
        ax.text(tx if tx is not None else (x0+x1)/2,
                ty if ty is not None else (y0+y1)/2, label,
                ha="center", va="center", color=INK, fontsize=8.5,
                bbox=dict(facecolor="white", edgecolor="none", pad=1))


box(1.55, 7.02, 3.6, .43, 'D01–D02  Source identity and single-dose scope', weight='bold')
box(1.55, 6.27, 3.6, .43, 'D03  Visit-level Lp(a) data available?', weight='bold')
arrow(3.35, 7.02, 3.35, 6.70)
box(.12, 4.65, 2.02, 1.18,
    'D04  Nissen 2023/24\nLepodisiran / zerlasiran\nTabulated visit medians\nAssay and observation rules')
box(2.34, 4.65, 2.02, 1.18,
    'D05–D07  Sohn olpasiran\nApproximate exploratory means\nAI-assisted; sole-author review\nNo independent second reader')
box(4.56, 4.65, 2.02, 1.18,
    'D06  Koren 2022\nNo visit series extracted\nContext only\nNo curve metrics', STOP)
arrow(2.25, 6.27, 1.13, 5.83, 'Table', 1.48, 6.12)
arrow(3.35, 6.27, 3.35, 5.83, 'Plot', 3.60, 6.06)
arrow(4.45, 6.27, 5.57, 5.83, 'No', 5.18, 6.12)
box(.65, 3.62, 5.4, .68,
    'D08–D11  Preserve mean versus median\nObserved maxima and threshold status / visit brackets\nZerlasiran crossing interpolation and visit sensitivity')
arrow(1.13, 4.65, 2.05, 4.30)
arrow(3.35, 4.65, 3.35, 4.30)
box(.65, 2.77, 5.4, .45,
    'D12  Day 15–225 covered without extrapolation?', weight='bold')
arrow(3.35, 3.62, 3.35, 3.22)
box(.12, 1.36, 2.52, .95,
    'No primary-window area\nLepodisiran 4 mg ends day 197\nKeep observed trajectory\nand threshold status', STOP)
box(2.92, 1.36, 3.66, .95,
    'D13  AUEC / 210 days = time average\nRetain olpasiran reading tolerance\nShorter-window and area\nvisit-deletion / timing checks')
arrow(2.1, 2.77, 1.38, 2.31, 'No', 1.58, 2.62)
arrow(4.6, 2.77, 4.75, 2.31, 'Yes', 5.0, 2.58)
box(.65, .15, 5.4, .75,
    'D14–D16  Source-labeled outputs, audit and interpretation\nEvidence appraisal and follow-up study design\nNot product ranking, patient redosing\nor real-world effectiveness')
arrow(1.38, 1.36, 2.10, .90)
arrow(4.75, 1.36, 4.35, .90)

for suffix in ("pdf", "svg", "png"):
    metadata = {"CreationDate": None, "ModDate": None} if suffix == "pdf" else {"Date": None} if suffix == "svg" else None
    # Fixed physical width preserves 8.5–9 pt lettering when embedded at 6.7 in.
    fig.savefig(OUT / f"decision_tree.{suffix}", facecolor="white", metadata=metadata)
svg_path = OUT / "decision_tree.svg"
svg_path.write_text("\n".join(line.rstrip() for line in svg_path.read_text().splitlines()) + "\n")
plt.close(fig)
