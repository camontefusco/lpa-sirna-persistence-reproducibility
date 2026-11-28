#!/usr/bin/env python3
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "zerlasiran_etable3_multiple_dose.csv"
OUTPUT = ROOT / "data" / "zerlasiran_repeat_dose_metrics.csv"

groups = defaultdict(list)
with INPUT.open(newline="") as f:
    for row in csv.DictReader(f):
        groups[row["dose_regimen"]].append((float(row["time_days"]), -float(row["percent_change"])))

fields = ["drug", "trial_id", "dose_regimen", "total_nominal_dose_mg", "emax_reduction", "t50_interpolated_days", "t80_interpolated_days", "t90_interpolated_days", "t50_right_censored", "t80_right_censored", "t90_right_censored", "reduction_at_day201"]
with OUTPUT.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    for regimen, values in sorted(groups.items()):
        values.sort()
        row = {"drug": "zerlasiran", "trial_id": "NCT04606602", "dose_regimen": regimen, "total_nominal_dose_mg": 2 * float(regimen.split()[0]), "emax_reduction": max(r for _, r in values), "reduction_at_day201": values[-1][1]}
        for threshold in (50, 80, 90):
            crossing = ""
            for (t0, r0), (t1, r1) in zip(values, values[1:]):
                if r0 >= threshold and r1 < threshold:
                    crossing = round(t0 + (threshold-r0) * (t1-t0) / (r1-r0), 2)
            row[f"t{threshold}_interpolated_days"] = crossing
            row[f"t{threshold}_right_censored"] = "yes" if not crossing and values[-1][1] >= threshold else "no"
        writer.writerow(row)
