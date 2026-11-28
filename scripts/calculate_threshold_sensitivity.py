#!/usr/bin/env python3
"""Descriptive visit-bracket and one-visit-deletion checks for zerlasiran medians.

These are cohort-summary curve diagnostics, not sampling uncertainty or
participant-level time-to-event estimates. The deletion check removes one
interior post-peak reported visit at a time, retaining the peak and final visit.
"""

import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "zerlasiran_etable2_single_dose.csv"
OUTPUT = ROOT / "data" / "zerlasiran_threshold_sensitivity.csv"


def crossings(points, threshold):
    found = []
    for (left_day, left_value), (right_day, right_value) in zip(points, points[1:]):
        if left_value >= threshold > right_value:
            estimate = left_day + (threshold - left_value) * (right_day - left_day) / (right_value - left_value)
            found.append((left_day, right_day, estimate))
    return found


groups = defaultdict(list)
with SOURCE.open(newline="", encoding="utf-8") as handle:
    for row in csv.DictReader(handle):
        groups[row["dose_mg"]].append((float(row["time_days"]), -float(row["percent_change"])))

fields = [
    "drug", "trial_id", "dose_mg", "summary_statistic", "threshold_pct",
    "last_above_day", "last_above_reduction_pct", "first_below_day",
    "first_below_reduction_pct", "bracket_width_days", "linear_crossing_day",
    "downward_crossings_count", "leave_one_visit_out_min_day",
    "leave_one_visit_out_max_day", "leave_one_visit_out_scenarios",
]
with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for dose, points in sorted(groups.items(), key=lambda item: float(item[0])):
        points.sort()
        peak_index = max(range(len(points)), key=lambda index: points[index][1])
        for threshold in (50, 80, 90):
            found = crossings(points, threshold)
            if not found:
                raise ValueError(f"No descending crossing for zerlasiran {dose} mg at {threshold}%")
            left, right, estimate = found[-1]  # Same last-crossing rule as the primary metric.
            values = dict(points)
            alternatives = []
            for index in range(peak_index + 1, len(points) - 1):
                reduced_points = points[:index] + points[index + 1:]
                reduced_crossings = crossings(reduced_points, threshold)
                if reduced_crossings:
                    alternatives.append(reduced_crossings[-1][2])
            writer.writerow({
                "drug": "zerlasiran", "trial_id": "NCT04606602", "dose_mg": dose,
                "summary_statistic": "median", "threshold_pct": threshold,
                "last_above_day": int(left), "last_above_reduction_pct": values[left],
                "first_below_day": int(right), "first_below_reduction_pct": values[right],
                "bracket_width_days": int(right - left),
                "linear_crossing_day": round(estimate, 2),
                "downward_crossings_count": len(found),
                "leave_one_visit_out_min_day": round(min(alternatives), 2),
                "leave_one_visit_out_max_day": round(max(alternatives), 2),
                "leave_one_visit_out_scenarios": len(alternatives),
            })
print(f"Wrote six zerlasiran threshold diagnostics to {OUTPUT}")
