#!/usr/bin/env python3
"""Check the implemented D08-D13 gates against source and derived CSV files."""

import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
START, END = 15.0, 225.0


def rows(name):
    with (DATA / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def key(row):
    return row["drug"], row["trial_id"], row["dose_mg"], row.get("population", "")


def close(a, b, tolerance=0.11):
    assert abs(float(a) - float(b)) <= tolerance, (a, b)


def interpolate(points, day):
    for time, value in points:
        if time == day:
            return value
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t0 < day < t1:
            return v0 + (v1 - v0) * (day - t0) / (t1 - t0)
    raise AssertionError(f"No observed points around day {day}")


def area(points):
    return sum((t1 - t0) * (v0 + v1) / 2 for (t0, v0), (t1, v1) in zip(points, points[1:]))


def main():
    source_specs = (
        ("olpasiran_sohn_figure3_pixels.csv", "mean", "figure_digitized"),
        ("lepodisiran_etable4_single_dose.csv", "median", "supplement_table"),
        ("zerlasiran_etable2_single_dose.csv", "median", "supplement_table"),
    )
    groups = defaultdict(list)
    for filename, statistic, evidence in source_specs:
        for row in rows(filename):
            assert row["drug"] in ("olpasiran", "lepodisiran", "zerlasiran")
            if evidence == "figure_digitized":
                assert row["source_figure"] == "Figure 3" and row["pdf_page"] == "7"
                reduction = (float(row["pixel_y"]) - 128) * 100 / 451
                assert float(row["digitization_uncertainty_pp"]) in (3, 5)
            else:
                assert row["summary_statistic"] == statistic
                column = "lp_a_change_pct" if row["drug"] == "lepodisiran" else "percent_change"
                reduction = -float(row[column])
            groups[key(row)].append((float(row["time_days"]), reduction, statistic, evidence))

    outputs = {key(row): row for row in rows("common_window_auec_day15_225.csv")}
    assert len(groups) == len(outputs) == 13
    assert {drug: sum(k[0] == drug for k in groups) for drug in ("olpasiran", "lepodisiran", "zerlasiran")} == {
        "olpasiran": 5, "lepodisiran": 6, "zerlasiran": 2,
    }
    complete = 0
    excluded = []
    for cohort, values in groups.items():
        values.sort()
        assert len(values) >= 2, cohort
        assert len({v[0] for v in values}) == len(values), f"Duplicate visit: {cohort}"
        out = outputs[cohort]
        points = [(time, reduction) for time, reduction, _, _ in values]
        assert out["summary_statistic"] == values[0][2]
        assert out["evidence_type"] == values[0][3]
        assert out["window_start_day"] == "15" and out["window_end_day"] == "225"
        close(out["first_observed_day"], points[0][0], 0.001)
        close(out["last_observed_day"], points[-1][0], 0.001)
        covered = points[0][0] <= START and points[-1][0] >= END
        if not covered:
            assert out["coverage_status"] == "insufficient_follow_up", cohort
            assert not out["auec_day15_225_percent_days"] and not out["mean_reduction_day15_225_pct"]
            excluded.append(cohort)
            continue
        complete += 1
        assert out["coverage_status"] == "complete_window", cohort
        curve = [(START, interpolate(points, START))]
        curve.extend((t, r) for t, r in points if START < t < END)
        curve.append((END, interpolate(points, END)))
        auec = area(curve)
        close(out["auec_day15_225_percent_days"], auec)
        close(out["mean_reduction_day15_225_pct"], auec / (END - START))
        assert out["interpolated_start"] == ("no" if any(t == START for t, _ in points) else "yes")
        assert out["interpolated_end"] == ("no" if any(t == END for t, _ in points) else "yes")
        if cohort[0] == "olpasiran":
            assert out["figure_reading_tolerance_auec_percent_days"]
        else:
            assert not out["figure_reading_tolerance_auec_percent_days"]

    assert complete == 12 and excluded == [("lepodisiran", "NCT04914546", "4", "")], excluded

    digitized = {key(row) + (row["time_days"],): row for row in rows("olpasiran_sohn_figure3_digitized.csv")}
    source_pixels = rows("olpasiran_sohn_figure3_pixels.csv")
    assert len(source_pixels) == len(digitized) == 35
    for row in source_pixels:
        derived = digitized[key(row) + (row["time_days"],)]
        expected = -round((float(row["pixel_y"]) - 128) * 100 / 451, 1)
        close(derived["lpa_percent_change_digitized"], expected, 0.001)

    threshold_rows = rows("pd_censoring_summary.csv")
    assert len(threshold_rows) == 39
    assert {int(r["threshold_pct"]) for r in threshold_rows} == {50, 80, 90}
    assert len({key(r) + (r["threshold_pct"],) for r in threshold_rows}) == 39
    lookup = {key(r) + (r["threshold_pct"],): r for r in threshold_rows}
    assert lookup[("lepodisiran", "NCT04914546", "608", "", "90")]["status"] == "right_censored_at_final_visit"
    assert lookup[("zerlasiran", "NCT04606602", "300", "", "50")]["estimated_descending_crossing_day"] == "292.5"
    assert lookup[("lepodisiran", "NCT04914546", "96", "", "90")]["status"] == "crossing_at_observed_visit"
    assert lookup[("olpasiran", "NCT04987320", "225", "Japanese", "90")]["status"] == "uncertain_at_final_with_reading_tolerance"

    sensitivity = rows("zerlasiran_threshold_sensitivity.csv")
    assert len(sensitivity) == 6
    zerlasiran_source = defaultdict(dict)
    for row in rows("zerlasiran_etable2_single_dose.csv"):
        zerlasiran_source[row["dose_mg"]][float(row["time_days"])] = -float(row["percent_change"])
    for row in sensitivity:
        dose, threshold = row["dose_mg"], row["threshold_pct"]
        left, right = float(row["last_above_day"]), float(row["first_below_day"])
        source = zerlasiran_source[dose]
        days = sorted(source)
        assert days[days.index(left) + 1] == right
        assert source[left] == float(row["last_above_reduction_pct"]) >= float(threshold)
        assert source[right] == float(row["first_below_reduction_pct"]) < float(threshold)
        estimate = left + (float(threshold) - source[left]) * (right - left) / (source[right] - source[left])
        close(row["linear_crossing_day"], estimate, 0.011)
        close(row["bracket_width_days"], right - left, 0.001)
        close(row["linear_crossing_day"], lookup[("zerlasiran", "NCT04606602", dose, "", threshold)]["estimated_descending_crossing_day"], 0.001)
        assert int(row["leave_one_visit_out_scenarios"]) == 5
        assert float(row["leave_one_visit_out_min_day"]) <= float(row["leave_one_visit_out_max_day"])
    assert sensitivity[0]["leave_one_visit_out_min_day"] == "217.5"
    assert sensitivity[3]["leave_one_visit_out_max_day"] == "256.29"

    print(f"Decision gates validated: {len(groups)} cohorts; {complete} common-window AUECs; "
          f"{len(excluded)} documented exclusion; {len(source_pixels)} figure points; "
          f"{len(threshold_rows)} threshold decisions")


if __name__ == "__main__":
    main()
