#!/usr/bin/env python3
"""Render source-labelled single-dose Lp(a) pharmacodynamic curves."""

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_STEM = ROOT / "outputs" / "figures" / "single_dose_pd_curves"


def read_rows(filename, value_column, label_column=None):
    groups = defaultdict(list)
    with (ROOT / "data" / filename).open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            label = f"{row['dose_mg']} mg"
            if label_column:
                label += f" ({row[label_column]})"
            groups[label].append((float(row["time_days"]), -float(row[value_column])))
    return {label: sorted(points) for label, points in sorted(groups.items(), key=lambda item: (float(item[0].split()[0]), item[0]))}


olpasiran = read_rows("olpasiran_sohn_figure3_digitized.csv", "lpa_percent_change_digitized", "population")
lepodisiran = read_rows("lepodisiran_etable4_single_dose.csv", "lp_a_change_pct")
zerlasiran = read_rows("zerlasiran_etable2_single_dose.csv", "percent_change")

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "axes.spines.top": False, "axes.spines.right": False,
    "svg.hashsalt": "lpa-sirna-pd-curves-v2",
})
fig, axes = plt.subplots(3, 1, figsize=(6.85, 8.9), sharex=True, sharey=True)
panels = [
    ("a  Olpasiran", "NCT04987320 | approximate mean, digitized plot", olpasiran),
    ("b  Lepodisiran", "NCT04914546 | median, supplement table", lepodisiran),
    ("c  Zerlasiran", "NCT04606602 | median, supplement table", zerlasiran),
]
styles = [
    ("-", "o"), ("--", "s"), ("-.", "^"), (":", "D"),
    ((0, (5, 2, 1, 2)), "v"), ((0, (2, 1)), "P"),
]

for ax, (title, subtitle, groups) in zip(axes, panels):
    for (line_style, marker), (label, points) in zip(styles, groups.items()):
        times, reductions = zip(*points)
        ax.plot(times, reductions, linestyle=line_style, marker=marker,
                markersize=4.1, linewidth=1.35, color="black",
                markerfacecolor="white", markeredgewidth=0.85, label=label)
    ax.axvline(225, color="#999999", linestyle="--", linewidth=0.8, zorder=0)
    ax.axhline(90, color="#aaaaaa", linestyle=":", linewidth=0.8, zorder=0)
    ax.set_xlim(0, 375)
    ax.set_ylim(-25, 105)
    ax.set_xticks([0, 90, 180, 270, 365])
    ax.set_yticks([-20, 0, 20, 40, 60, 80, 100])
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.55)
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold", pad=15)
    ax.text(0, 1.01, subtitle, transform=ax.transAxes, fontsize=8.2,
            color="#333333", va="bottom")
    ax.legend(frameon=False, fontsize=8.2, loc="center left",
              bbox_to_anchor=(1.01, 0.5), handlelength=2.7,
              borderaxespad=0.0, labelspacing=0.55)

axes[1].set_ylabel("Lp(a) reduction from baseline (%)")
axes[-1].set_xlabel("Days after one dose")
axes[-1].tick_params(axis="x", labelbottom=True)
fig.subplots_adjust(left=0.125, right=0.685, top=0.92, bottom=0.11, hspace=0.48)
OUTPUT_STEM.parent.mkdir(parents=True, exist_ok=True)
for suffix in ("pdf", "svg", "png"):
    metadata = {"CreationDate": None, "ModDate": None} if suffix == "pdf" else {"Date": None} if suffix == "svg" else None
    fig.savefig(OUTPUT_STEM.with_suffix(f".{suffix}"), dpi=300,
                facecolor="white", metadata=metadata)
svg_path = OUTPUT_STEM.with_suffix(".svg")
svg_path.write_text("\n".join(line.rstrip() for line in svg_path.read_text().splitlines()) + "\n")
plt.close(fig)
print(OUTPUT_STEM)
