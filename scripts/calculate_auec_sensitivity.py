#!/usr/bin/env python3
"""Exploratory window and one-interior-visit deletion AUEC diagnostics.

Keep all source visits at or outside the window boundaries. Delete only one
visit strictly inside each window, including peaks if eligible. Deleting an
interior visit can change the interpolated value at a window boundary.
These perturbations are not sampling intervals or statistical comparisons.
"""
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
WINDOWS = ((15, 225), (15, 180), (15, 197))


def load():
    groups = defaultdict(list)
    sources = (
        ("olpasiran_sohn_figure3_pixels.csv", "pixel_y", "mean", "figure_digitized"),
        ("lepodisiran_etable4_single_dose.csv", "lp_a_change_pct", "median", "supplement_table"),
        ("zerlasiran_etable2_single_dose.csv", "percent_change", "median", "supplement_table"),
    )
    for filename, field, statistic, evidence in sources:
        with (DATA / filename).open(newline="") as handle:
            for row in csv.DictReader(handle):
                key = (row["drug"], row["trial_id"], row["dose_mg"], row.get("population", ""), statistic, evidence)
                reduction = (float(row[field]) - 128) * 100 / 451 if field == "pixel_y" else -float(row[field])
                groups[key].append((float(row["time_days"]), reduction))
    return {key: sorted(points) for key, points in groups.items()}


def integrate(points, start, end):
    if points[0][0] > start or points[-1][0] < end:
        return None
    # Clip and integrate each original segment, without extrapolation.
    area = 0.0
    for (t0, r0), (t1, r1) in zip(points, points[1:]):
        left, right = max(start, t0), min(end, t1)
        if left < right:
            slope = (r1 - r0) / (t1 - t0)
            area += (right - left) * ((r0 + slope * (left - t0)) + (r0 + slope * (right - t0))) / 2
    return area


def write(name, rows):
    with (DATA / name).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    summaries, scenarios = [], []
    for key, points in sorted(load().items(), key=lambda item: (item[0][0], float(item[0][2]), item[0][3])):
        drug, trial, dose, population, statistic, evidence = key
        base = dict(drug=drug, trial_id=trial, dose_mg=dose, population=population,
                    summary_statistic=statistic, evidence_type=evidence)
        for start, end in WINDOWS:
            area = integrate(points, start, end)
            common = dict(base, window_start_day=start, window_end_day=end)
            alternatives = []
            if area is not None:
                nominal = area / (end - start)
                for index, (day, _) in enumerate(points):
                    if start < day < end:
                        alt_area = integrate(points[:index] + points[index + 1:], start, end)
                        assert alt_area is not None
                        value = alt_area / (end - start)
                        alternatives.append(value)
                        scenarios.append(dict(common, removed_visit_day=day,
                                              nominal_time_average_pct=round(nominal, 6),
                                              perturbed_time_average_pct=round(value, 6),
                                              difference_pp=round(value - nominal, 6)))
            summaries.append(dict(common,
                coverage_status="complete_window" if area is not None else "insufficient_follow_up",
                nominal_auec_percent_days=round(area, 6) if area is not None else "",
                nominal_time_average_pct=round(nominal, 6) if area is not None else "",
                deletion_scenarios=len(alternatives),
                deletion_min_time_average_pct=round(min(alternatives), 6) if alternatives else "",
                deletion_max_time_average_pct=round(max(alternatives), 6) if alternatives else "",
                max_absolute_difference_pp=round(max(abs(value - nominal) for value in alternatives), 6) if alternatives else ""))
    # Reconcile the independent segment-clipping implementation to the primary output.
    with (DATA / "common_window_auec_day15_225.csv").open(newline="") as handle:
        primary = {(r["drug"], r["dose_mg"], r["population"]): r for r in csv.DictReader(handle)}
    for row in summaries:
        if row["window_end_day"] == 225:
            old = primary[(row["drug"], row["dose_mg"], row["population"])]
            assert row["coverage_status"] == old["coverage_status"]
            if row["coverage_status"] == "complete_window":
                assert abs(row["nominal_auec_percent_days"] - float(old["auec_day15_225_percent_days"])) <= 0.051
                assert abs(row["nominal_time_average_pct"] - float(old["mean_reduction_day15_225_pct"])) <= 0.051
    write("auec_window_sensitivity.csv", summaries)
    write("auec_visit_deletion_scenarios.csv", scenarios)
    print(f"Primary estimates reconciled; wrote {len(summaries)} window rows and {len(scenarios)} deletion scenarios")


if __name__ == "__main__":
    main()
