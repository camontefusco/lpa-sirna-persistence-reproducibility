#!/usr/bin/env python3
"""Calculate empirical persistence metrics from lepodisiran eTable 4 medians."""

import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "lepodisiran_etable4_single_dose.csv"
OUTPUT = ROOT / "data" / "lepodisiran_metrics.csv"


def trapz(points):
    return sum((x1 - x0) * (y0 + y1) / 2 for (x0, y0), (x1, y1) in zip(points, points[1:]))


groups = defaultdict(list)
with INPUT.open(newline="", encoding="utf-8") as handle:
    for row in csv.DictReader(handle):
        groups[row["dose_mg"]].append((float(row["time_days"]), -float(row["lp_a_change_pct"])))

fields = [
    "drug", "trial_id", "dose_mg", "summary_statistic", "n_timepoints",
    "emax_reduction", "t50_last_observed_days", "t80_last_observed_days",
    "t90_last_observed_days", "t50_interpolated_days", "t80_interpolated_days",
    "t90_interpolated_days", "auec_reduction_days", "final_time_days",
    "final_reduction", "right_censored_thresholds",
]

with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for dose, values in sorted(groups.items(), key=lambda item: float(item[0])):
        values.sort()
        row = {
            "drug": "lepodisiran",
            "trial_id": "NCT04914546",
            "dose_mg": dose,
            "summary_statistic": "median",
            "n_timepoints": len(values),
            "emax_reduction": max(reduction for _, reduction in values),
            "final_time_days": values[-1][0],
            "final_reduction": values[-1][1],
        }
        censored = []
        for threshold in (50, 80, 90):
            eligible = [time for time, reduction in values if reduction >= threshold]
            row[f"t{threshold}_last_observed_days"] = max(eligible) if eligible else ""
            crossing = ""
            for (t0, r0), (t1, r1) in zip(values, values[1:]):
                if r0 >= threshold > r1:
                    crossing = round(t0 + (threshold - r0) * (t1 - t0) / (r1 - r0), 2)
            row[f"t{threshold}_interpolated_days"] = crossing
            if values[-1][1] >= threshold:
                censored.append(f">{values[-1][0]}d at {threshold}%")
        row["auec_reduction_days"] = round(trapz(values), 2)
        row["right_censored_thresholds"] = "; ".join(censored)
        writer.writerow(row)
