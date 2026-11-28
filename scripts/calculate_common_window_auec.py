#!/usr/bin/env python3
"""Calculate descriptive Lp(a) reduction AUEC over a shared day 15-225 window."""

import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "common_window_auec_day15_225.csv"
START, END = 15.0, 225.0


def read_groups(path, change_field, evidence_type, statistic, tolerance_field=None):
    groups = defaultdict(list)
    with (ROOT / path).open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            key = (row["drug"], row["trial_id"], row["dose_mg"], row.get("population", ""), evidence_type, statistic)
            tolerance = float(row[tolerance_field]) if tolerance_field else 0.0
            reduction = ((float(row["pixel_y"]) - 128.0) * 100.0 / 451.0) if change_field == "pixel_y" else -float(row[change_field])
            groups[key].append((float(row["time_days"]), reduction, tolerance))
    return groups


def interpolate(points, time):
    for t, value in points:
        if t == time:
            return value
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 < time < t1:
            return v0 + (v1 - v0) * (time - t0) / (t1 - t0)
    raise ValueError(f"Time {time} is outside observed visits")


def trapz(points):
    return sum((t1 - t0) * (v0 + v1) / 2 for (t0, v0), (t1, v1) in zip(points, points[1:]))


all_groups = {}
for groups in (
    read_groups("data/olpasiran_sohn_figure3_pixels.csv", "pixel_y", "figure_digitized", "mean", "digitization_uncertainty_pp"),
    read_groups("data/lepodisiran_etable4_single_dose.csv", "lp_a_change_pct", "supplement_table", "median"),
    read_groups("data/zerlasiran_etable2_single_dose.csv", "percent_change", "supplement_table", "median"),
):
    all_groups.update(groups)

fields = [
    "drug", "trial_id", "dose_mg", "population", "summary_statistic", "evidence_type",
    "window_start_day", "window_end_day", "coverage_status", "first_observed_day",
    "last_observed_day", "interpolated_start", "interpolated_end",
    "auec_day15_225_percent_days", "mean_reduction_day15_225_pct",
    "figure_reading_tolerance_auec_percent_days",
]
with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for key, values in sorted(all_groups.items(), key=lambda item: (item[0][0], float(item[0][2]), item[0][3])):
        drug, trial, dose, population, evidence_type, statistic = key
        values.sort()
        record = {
            "drug": drug, "trial_id": trial, "dose_mg": dose, "population": population,
            "summary_statistic": statistic, "evidence_type": evidence_type,
            "window_start_day": int(START), "window_end_day": int(END),
            "first_observed_day": values[0][0], "last_observed_day": values[-1][0],
        }
        if values[0][0] > START or values[-1][0] < END:
            record["coverage_status"] = "insufficient_follow_up"
            writer.writerow(record)
            continue
        reduction_points = [(time, reduction) for time, reduction, _ in values]
        tolerance_points = [(time, tolerance) for time, _, tolerance in values]
        start_reduction = interpolate(reduction_points, START)
        end_reduction = interpolate(reduction_points, END)
        start_tolerance = interpolate(tolerance_points, START)
        end_tolerance = interpolate(tolerance_points, END)
        curve = [(START, start_reduction)] + [(t, r) for t, r in reduction_points if START < t < END] + [(END, end_reduction)]
        tolerance_curve = [(START, start_tolerance)] + [(t, e) for t, e in tolerance_points if START < t < END] + [(END, end_tolerance)]
        area = trapz(curve)
        record.update({
            "coverage_status": "complete_window", "interpolated_start": "no" if any(t == START for t, _ in reduction_points) else "yes",
            "interpolated_end": "yes" if not any(t == END for t, _ in reduction_points) else "no",
            "auec_day15_225_percent_days": round(area, 1),
            "mean_reduction_day15_225_pct": round(area / (END - START), 1),
            "figure_reading_tolerance_auec_percent_days": round(trapz(tolerance_curve), 1) if evidence_type == "figure_digitized" else "",
        })
        writer.writerow(record)
