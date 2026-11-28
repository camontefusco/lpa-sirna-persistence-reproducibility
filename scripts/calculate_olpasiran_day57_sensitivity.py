#!/usr/bin/env python3
"""Quantify the AUEC effect of overlapping 75 mg markers at day 57."""

import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "olpasiran_sohn_figure3_pixels.csv"
OUTPUT = ROOT / "data" / "olpasiran_day57_sensitivity.csv"
ALTERNATIVES = {("75", "Japanese"): 546, ("75", "non-Japanese"): 561}


def reduction(pixel_y):
    return (pixel_y - 128) * 100 / 451


def area(points):
    return sum((t1 - t0) * (r0 + r1) / 2 for (t0, r0), (t1, r1) in zip(points, points[1:]))


groups = defaultdict(list)
with SOURCE.open(newline="", encoding="utf-8") as handle:
    for row in csv.DictReader(handle):
        key = (row["dose_mg"], row["population"])
        groups[key].append((int(row["time_days"]), int(row["pixel_y"])))

fields = [
    "drug", "trial_id", "dose_mg", "population", "time_days",
    "retained_pixel_y", "alternate_color_peak_y", "retained_auec_day15_225",
    "alternate_auec_day15_225", "difference_percent_days",
    "difference_time_averaged_pct_points",
]
with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for key, alternate_y in ALTERNATIVES.items():
        values = sorted(groups[key])
        retained_y = next(y for time, y in values if time == 57)
        retained = area([(time, reduction(y)) for time, y in values])
        alternate = area([(time, reduction(alternate_y if time == 57 else y)) for time, y in values])
        writer.writerow({
            "drug": "olpasiran", "trial_id": "NCT04987320", "dose_mg": key[0],
            "population": key[1], "time_days": 57, "retained_pixel_y": retained_y,
            "alternate_color_peak_y": alternate_y,
            "retained_auec_day15_225": round(retained, 1),
            "alternate_auec_day15_225": round(alternate, 1),
            "difference_percent_days": round(alternate - retained, 1),
            "difference_time_averaged_pct_points": round((alternate - retained) / 210, 2),
        })
