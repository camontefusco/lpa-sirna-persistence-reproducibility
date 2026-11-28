#!/usr/bin/env python3
"""Generate current T50/T80/T90 status for all primary single-dose cohorts."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUT = DATA / "pd_censoring_summary.csv"


def read(name):
    with (DATA / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


fields = [
    "drug", "trial_id", "dose_mg", "population", "summary_statistic",
    "threshold_pct", "last_observed_at_or_above_day", "estimated_descending_crossing_day",
    "final_visit_day", "final_reduction_pct", "status", "source_metric_file",
]
result = []

for source in ("lepodisiran_metrics.csv", "zerlasiran_metrics.csv", "olpasiran_sohn_figure3_metrics.csv"):
    for row in read(source):
        drug = row["drug"]
        for threshold in (50, 80, 90):
            if drug == "olpasiran":
                last = row[f"t{threshold}_last_observed_day"]
                crossing = ""  # No point-level crossing is estimated from the plot.
                final_day = row["window_end_day"]
                final_reduction = row["final_reduction_pct"]
                figure_status = row[f"t{threshold}_final_status"]
                if not last:
                    status = "not_reached_in_observed_visits"
                elif figure_status == "above_at_final_with_reading_tolerance":
                    status = "right_censored_with_reading_tolerance"
                elif figure_status == "uncertain_at_final_with_reading_tolerance":
                    status = "uncertain_at_final_with_reading_tolerance"
                else:
                    status = "below_at_final_crossing_not_estimated"
                statistic = "mean_figure_digitized_approximate"
            else:
                last = row[f"t{threshold}_last_observed_days"]
                crossing = row[f"t{threshold}_interpolated_days"]
                final_day = row["final_time_days"] if drug == "lepodisiran" else "365"
                final_reduction = row["final_reduction"] if drug == "lepodisiran" else row["final_reduction_at_day365"]
                if not last:
                    status = "not_reached_in_observed_visits"
                elif float(final_reduction) >= threshold:
                    status = "right_censored_at_final_visit"
                elif crossing:
                    status = ("crossing_at_observed_visit" if float(crossing) == float(last)
                              else "descending_crossing_interpolated")
                else:
                    status = "below_at_final_crossing_not_estimated"
                statistic = "median"
            result.append({
                "drug": drug, "trial_id": row["trial_id"], "dose_mg": row["dose_mg"],
                "population": row.get("population", ""), "summary_statistic": statistic,
                "threshold_pct": threshold, "last_observed_at_or_above_day": last,
                "estimated_descending_crossing_day": crossing, "final_visit_day": final_day,
                "final_reduction_pct": final_reduction, "status": status,
                "source_metric_file": source,
            })

with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(result)
print(f"Wrote {len(result)} threshold decisions to {OUTPUT}")
