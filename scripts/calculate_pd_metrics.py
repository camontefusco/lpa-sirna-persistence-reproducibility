#!/usr/bin/env python3
"""Calculate empirical persistence metrics from the provenance-controlled PD table."""
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "pd_longitudinal.csv"
OUTPUT = ROOT / "data" / "pd_metrics.csv"

def num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

def trapz(points):
    return sum((x1-x0)*(y0+y1)/2 for (x0,y0),(x1,y1) in zip(points, points[1:]))

def main():
    groups = defaultdict(list)
    with INPUT.open(newline="") as f:
        for row in csv.DictReader(f):
            t, remaining = num(row.get("time_days")), num(row.get("percent_remaining"))
            if t is not None and remaining is not None:
                key = (row["drug"], row["trial_id"], row["dose_mg"], row["mean_or_median"])
                groups[key].append((t, 100.0 - remaining))
    fields = ["drug","trial_id","dose_mg","summary_statistic","n_timepoints","emax_reduction","t50_days","t80_days","t90_days","auec_reduction_days","right_censored","persistence_estimable"]
    results = []
    for (drug, trial, dose, statistic), values in sorted(groups.items()):
        values.sort()
        emax = max(r for _, r in values)
        row = {"drug": drug, "trial_id": trial, "dose_mg": dose, "summary_statistic": statistic, "emax_reduction": round(emax, 4)}
        row["n_timepoints"] = len(values)
        if len(values) > 1:
            for threshold in (50, 80, 90):
                eligible = [t for t, reduction in values if reduction >= threshold]
                row[f"t{threshold}_days"] = max(eligible) if eligible else ""
            row["auec_reduction_days"] = round(trapz(values), 4)
            row["right_censored"] = "yes" if values[-1][1] >= 50 else "no"
            row["persistence_estimable"] = "yes"
        else:
            row.update({"t50_days": "", "t80_days": "", "t90_days": "", "auec_reduction_days": "", "right_censored": "not_assessed", "persistence_estimable": "no"})
        results.append(row)
    with OUTPUT.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)

if __name__ == "__main__":
    main()
