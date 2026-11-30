#!/usr/bin/env python3
"""Check first-pass Figure 3 y-coordinates against local colour evidence.

Usage: python3 scripts/check_olpasiran_pixel_colors.py /path/to/extracted.jpg
The image must be the native 1001 x 839 JPEG embedded on PDF page 7.
"""

import csv
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "olpasiran_sohn_figure3_pixels.csv"
OUTPUT = ROOT / "data" / "olpasiran_sohn_figure3_color_check.csv"

COLORS = {
    ("3", "Japanese"): (110, 110, 240),
    ("9", "Japanese"): (215, 105, 110),
    ("75", "Japanese"): (70, 140, 125),
    ("75", "non-Japanese"): (190, 100, 225),
    ("225", "Japanese"): (130, 100, 70),
}

if len(sys.argv) != 2:
    raise SystemExit("Provide the extracted native Figure 3 JPEG path")
image = np.asarray(Image.open(sys.argv[1]).convert("RGB"), dtype=float)
if image.shape != (839, 1001, 3):
    raise ValueError(f"Expected native image shape (839, 1001, 3), got {image.shape}")

with SOURCE.open(newline="", encoding="utf-8") as handle:
    source_rows = list(csv.DictReader(handle))

fields = ["drug", "trial_id", "dose_mg", "population", "time_days", "first_pass_y", "color_peak_y", "delta_pixels", "color_score", "review_flag"]
with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for row in source_rows:
        x, y = int(row["pixel_x"]), int(row["pixel_y"])
        target = np.asarray(COLORS[row["dose_mg"], row["population"]])
        region = image[y - 8:y + 9, x - 6:x + 7]
        distances = np.linalg.norm(region - target, axis=2)
        counts = (distances < 60).sum(axis=1)
        scores = np.convolve(counts, [1, 1, 1], mode="same")
        color_y = y - 8 + int(np.argmax(scores))
        score = int(scores.max())
        delta = color_y - y
        flag = "manual_review" if abs(delta) > 5 or score < 5 else "local_color_support"
        writer.writerow({
            "drug": row["drug"], "trial_id": row["trial_id"],
            "dose_mg": row["dose_mg"], "population": row["population"],
            "time_days": row["time_days"], "first_pass_y": y,
            "color_peak_y": color_y, "delta_pixels": delta,
            "color_score": score, "review_flag": flag,
        })
