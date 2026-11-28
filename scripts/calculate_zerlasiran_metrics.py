#!/usr/bin/env python3
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "zerlasiran_etable2_single_dose.csv"
OUTPUT = ROOT / "data" / "zerlasiran_metrics.csv"

def trapz(points):
    return sum((x1-x0)*(y0+y1)/2 for (x0,y0),(x1,y1) in zip(points, points[1:]))

groups = defaultdict(list)
with INPUT.open(newline="") as f:
    for row in csv.DictReader(f):
        groups[row["dose_mg"]].append((float(row["time_days"]), float(row["percent_change"])))

fields = ["drug", "trial_id", "dose_mg", "emax_reduction", "t50_last_observed_days", "t80_last_observed_days", "t90_last_observed_days", "t50_interpolated_days", "t80_interpolated_days", "t90_interpolated_days", "auec_reduction_days", "final_reduction_at_day365"]
with OUTPUT.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    for dose, values in sorted(groups.items(), key=lambda x: float(x[0])):
        values.sort()
        reductions = [(t, -change) for t, change in values]
        row = {"drug": "zerlasiran", "trial_id": "NCT04606602", "dose_mg": dose, "emax_reduction": max(r for _, r in reductions)}
        for threshold in (50, 80, 90):
            eligible = [t for t, reduction in reductions if reduction >= threshold]
            row[f"t{threshold}_last_observed_days"] = max(eligible) if eligible else ""
            crossing = ""
            for (t0, r0), (t1, r1) in zip(reductions, reductions[1:]):
                if r0 >= threshold and r1 < threshold:
                    crossing = round(t0 + (threshold-r0) * (t1-t0) / (r1-r0), 2)
            row[f"t{threshold}_interpolated_days"] = crossing
        row["auec_reduction_days"] = round(trapz(reductions), 2)
        row["final_reduction_at_day365"] = reductions[-1][1]
        writer.writerow(row)
