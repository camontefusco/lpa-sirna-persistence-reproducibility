#!/usr/bin/env python3
"""Convert manually read Sohn Figure 3 pixels to approximate PD metrics."""

import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "olpasiran_sohn_figure3_pixels.csv"
POINTS = ROOT / "data" / "olpasiran_sohn_figure3_digitized.csv"
METRICS = ROOT / "data" / "olpasiran_sohn_figure3_metrics.csv"

# Native embedded JPEG is 1001 x 839 px. Figure tick centers: 0% at y=128,
# -100% at y=579. All source pixel coordinates are retained in SOURCE.
ZERO_Y = 128.0
MINUS_100_Y = 579.0


def reduction_from_y(pixel_y):
    return (float(pixel_y) - ZERO_Y) * 100.0 / (MINUS_100_Y - ZERO_Y)


def area(points):
    return sum((t1 - t0) * (r0 + r1) / 2 for (t0, r0), (t1, r1) in zip(points, points[1:]))


groups = defaultdict(list)
with SOURCE.open(newline="", encoding="utf-8") as handle:
    source_rows = list(csv.DictReader(handle))

point_fields = list(source_rows[0]) + ["lpa_percent_change_digitized"]
with POINTS.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=point_fields, lineterminator="\n")
    writer.writeheader()
    for row in source_rows:
        reduction = reduction_from_y(row["pixel_y"])
        writer.writerow({**row, "lpa_percent_change_digitized": round(-reduction, 1)})
        key = (row["dose_mg"], row["population"])
        groups[key].append((float(row["time_days"]), reduction, float(row["digitization_uncertainty_pp"])))

metric_fields = [
    "drug", "trial_id", "dose_mg", "population", "summary_statistic",
    "evidence_type", "window_start_day", "window_end_day", "emax_reduction_pct",
    "t50_last_observed_day", "t80_last_observed_day", "t90_last_observed_day",
    "auec_day15_to225_percent_days", "auec_reading_tolerance_percent_days",
    "final_reduction_pct", "t50_final_status", "t80_final_status",
    "t90_final_status",
]
with METRICS.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=metric_fields, lineterminator="\n")
    writer.writeheader()
    for (dose, population), values in sorted(groups.items(), key=lambda item: (float(item[0][0]), item[0][1])):
        values.sort()
        curve = [(time, reduction) for time, reduction, _ in values]
        tolerance_curve = [(time, tolerance) for time, _, tolerance in values]
        final_reduction, final_tolerance = values[-1][1:]
        record = {
            "drug": "olpasiran", "trial_id": "NCT04987320", "dose_mg": dose,
            "population": population, "summary_statistic": "mean",
            "evidence_type": "figure_digitized_approximate",
            "window_start_day": values[0][0], "window_end_day": values[-1][0],
            "emax_reduction_pct": round(max(r for _, r in curve), 1),
            "auec_day15_to225_percent_days": round(area(curve), 1),
            "auec_reading_tolerance_percent_days": round(area(tolerance_curve), 1),
            "final_reduction_pct": round(final_reduction, 1),
        }
        for threshold in (50, 80, 90):
            eligible = [time for time, reduction in curve if reduction >= threshold]
            record[f"t{threshold}_last_observed_day"] = max(eligible) if eligible else ""
            if final_reduction - final_tolerance >= threshold:
                status = "above_at_final_with_reading_tolerance"
            elif final_reduction + final_tolerance < threshold:
                status = "below_at_final_with_reading_tolerance"
            else:
                status = "uncertain_at_final_with_reading_tolerance"
            record[f"t{threshold}_final_status"] = status
        writer.writerow(record)
