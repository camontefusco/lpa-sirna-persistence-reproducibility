#!/usr/bin/env python3
"""Check manuscript cohort counts, principal claims and AUEC table against CSVs."""

import csv
from decimal import Decimal, ROUND_HALF_UP
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
MANUSCRIPT = (ROOT / "manuscript_draft.md").read_text(encoding="utf-8")
ABSTRACT = MANUSCRIPT.split("**Results:**", 1)[1].split("**Conclusion:**", 1)[0]
RESULTS = MANUSCRIPT.split("## Results", 1)[1].split("## Discussion", 1)[0]


def rows(name):
    with (DATA / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def require_match(text, pattern, label):
    match = re.search(pattern, text, flags=re.S)
    assert match, f"Manuscript wording or claim missing: {label}"
    return match


def numeric(actual, expected, label, tolerance=0.001):
    assert abs(float(actual) - float(expected)) <= tolerance, f"{label}: manuscript {actual}, output {expected}"


def whole_day(value):
    return str(Decimal(value).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def main():
    common = rows("common_window_auec_day15_225.csv")
    by_key = {(r["drug"], r["dose_mg"], r["population"]): r for r in common}
    assert len(by_key) == 13
    olpa = {(r["dose_mg"], r["population"]): r for r in rows("olpasiran_sohn_figure3_metrics.csv")}
    lepod = {r["dose_mg"]: r for r in rows("lepodisiran_metrics.csv")}
    zerla = {r["dose_mg"]: r for r in rows("zerlasiran_metrics.csv")}
    assert (len(olpa), len(lepod), len(zerla)) == (5, 6, 2)

    # The manuscript's complete shared-window table must include every cohort,
    # with no duplicated or silently omitted row.
    table = MANUSCRIPT.split("| Product and cohort |", 1)[1].split("\n\n", 1)[0]
    table_rows = [line for line in table.splitlines() if line.startswith("| ")]
    table_rows = [line for line in table_rows if not line.startswith("|---")]
    actual = {}
    for line in table_rows:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        assert len(cells) == 4, line
        label, statistic, auec, average = cells
        assert label not in actual, f"Duplicate manuscript cohort: {label}"
        actual[label] = (statistic, auec, average)
    expected = {}
    for row in common:
        drug, dose, population = row["drug"], row["dose_mg"], row["population"]
        label = f"{drug.title()} {dose} mg" + (f", {population}" if population else "")
        statistic = "Digitized mean" if drug == "olpasiran" else "Table median"
        if row["coverage_status"] == "complete_window":
            auec = f"{float(row['auec_day15_225_percent_days']):,.1f}"
            average = f"{float(row['mean_reduction_day15_225_pct']):.1f}"
        else:
            auec = average = "Not estimable"
        expected[label] = (statistic, auec, average)
    assert actual == expected, f"Shared-window table mismatch: actual={actual}; expected={expected}"

    # Abstract: ordered values are checked against the named cohorts.
    abstract_pattern = (r"time-averaged reduction was approximately ([\d.]+)% and ([\d.]+)% "
                        r"for Japanese and non-Japanese olpasiran 75 mg, and ([\d.]+)% "
                        r"for olpasiran 225 mg.*?; ([\d.]+)% and ([\d.]+)% "
                        r"for lepodisiran 304 and 608 mg; and ([\d.]+)% and ([\d.]+)% "
                        r"for zerlasiran 300 and 600 mg")
    observed = require_match(ABSTRACT, abstract_pattern, "shared-window abstract values").groups()
    keys = [
        ("olpasiran", "75", "Japanese"), ("olpasiran", "75", "non-Japanese"),
        ("olpasiran", "225", "Japanese"), ("lepodisiran", "304", ""),
        ("lepodisiran", "608", ""), ("zerlasiran", "300", ""),
        ("zerlasiran", "600", ""),
    ]
    for value, key in zip(observed, keys):
        numeric(value, by_key[key]["mean_reduction_day15_225_pct"], f"Abstract AUEC average {key}")

    sensitivity_table = MANUSCRIPT.split("| Zerlasiran dose | Threshold |", 1)[1].split("\n\n", 1)[0]
    displayed = {}
    for line in sensitivity_table.splitlines():
        if not line.startswith("| ") or line.startswith("|---"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        assert len(cells) == 5, line
        dose, threshold, bracket, estimate, interval = cells
        displayed[(dose, threshold)] = (bracket, estimate, interval)
    sensitivity = rows("zerlasiran_threshold_sensitivity.csv")
    assert len(displayed) == len(sensitivity) == 6
    for row in sensitivity:
        key = (row["dose_mg"] + " mg", row["threshold_pct"] + "%")
        bracket, estimate, interval = displayed[key]
        expected_bracket = (f"{row['last_above_day']}; {int(float(row['last_above_reduction_pct']))}% → "
                            f"{row['first_below_day']}; {int(float(row['first_below_reduction_pct']))}%")
        assert bracket == expected_bracket, (key, bracket, expected_bracket)
        assert estimate == whole_day(row['linear_crossing_day']), (key, estimate)
        expected_interval = (whole_day(row['leave_one_visit_out_min_day']) + '–' +
                             whole_day(row['leave_one_visit_out_max_day']))
        assert interval == expected_interval, (key, interval, expected_interval)

    emax_match = require_match(
        RESULTS, r"approximate observed maximum cohort-mean reductions of (\d+)%, (\d+)%, (\d+)%, (\d+)%, and (\d+)%", "olpasiran cohort-mean maxima"
    )
    day225_match = require_match(
        RESULTS, r"At day 225, their approximate reductions were (\d+)%, (\d+)%, (\d+)%, (\d+)%, and (\d+)%", "olpasiran day 225"
    )
    olpa_keys = [("3", "Japanese"), ("9", "Japanese"), ("75", "Japanese"),
                 ("75", "non-Japanese"), ("225", "Japanese")]
    for value, key in zip(emax_match.groups(), olpa_keys):
        numeric(value, int(float(olpa[key]["emax_reduction_pct"]) + 0.5), f"Olpasiran Emax {key}")
    for value, key in zip(day225_match.groups(), olpa_keys):
        numeric(value, int(float(olpa[key]["final_reduction_pct"]) + 0.5), f"Olpasiran day 225 {key}")

    for dose, expected_value in (("304", "96"), ("608", "97")):
        numeric(lepod[dose]["emax_reduction"], expected_value, f"Lepodisiran Emax {dose}")
    require_match(RESULTS, r"lepodisiran 304 and 608 mg median curves reached observed maximum cohort-median reductions of 96% and 97%", "lep maxima prose")
    require_match(RESULTS, r"zerlasiran 300 and 600 mg median curves reached observed maximum cohort-median reductions of 96% and 98%", "zer maxima prose")
    for dose, value in (("300", 96), ("600", 98)):
        numeric(zerla[dose]["emax_reduction"], value, f"Zerlasiran Emax {dose}")
    for dose, value in (("300", 30), ("600", 29)):
        numeric(zerla[dose]["final_reduction_at_day365"], value, f"Zerlasiran final {dose}")
    require_match(RESULTS, r"at 30% and 29% reduction at day 365", "zerlasiran final prose")
    numeric(lepod["608"]["final_reduction"], 94, "Lepodisiran day 337")
    require_match(ABSTRACT, r"Lepodisiran 608 mg remained 94% below baseline at day 337", "lep final abstract")
    numeric(lepod["304"]["final_reduction"], 75, "Lepodisiran 304 mg day 337")
    require_match(RESULTS, r"304 mg cohort was at 75% median reduction at day 337", "lep 304 final prose")
    censor = {(r["drug"], r["dose_mg"], r["population"], r["threshold_pct"]): r
              for r in rows("pd_censoring_summary.csv")}
    assert all(censor[("lepodisiran", "608", "", str(threshold))]["status"] == "right_censored_at_final_visit"
               for threshold in (50, 80, 90))
    require_match(RESULTS, r"downward crossings of 50%, 80%, and 90% reduction were unobserved through that visit", "lep 608 censoring")
    # Presentation rounds derived crossing times, not source visit brackets.
    for row in rows('zerlasiran_threshold_sensitivity.csv'):
        expected_cells = [
            f"{row['dose_mg']} mg", f"{row['threshold_pct']}%",
            f"{row['last_above_day']}; {float(row['last_above_reduction_pct']):g}% → "
            f"{row['first_below_day']}; {float(row['first_below_reduction_pct']):g}%",
            whole_day(row['linear_crossing_day']),
            whole_day(row['leave_one_visit_out_min_day']) + '–' + whole_day(row['leave_one_visit_out_max_day'])]
        assert '| ' + ' | '.join(expected_cells) + ' |' in RESULTS, expected_cells
    assert MANUSCRIPT.index('Figure 1') < MANUSCRIPT.index('Figure 2'), 'Figure citation order'
    assert not re.search(r'\bT(?:50|80|90)\b', MANUSCRIPT), 'Ambiguous threshold shorthand'
    numeric(lepod["4"]["final_time_days"], 197, "Lepodisiran 4 mg follow-up")
    assert by_key[("lepodisiran", "4", "")]["coverage_status"] == "insufficient_follow_up"

    # Source table's initial active-cohort denominators.
    pixels = rows("olpasiran_sohn_figure3_pixels.csv")
    olpa_n = {(r["dose_mg"], r["population"]): int(r["n"]) for r in pixels}
    lepod_n = {r["dose_mg"]: int(r["n"]) for r in rows("lepodisiran_etable4_single_dose.csv")}
    zerla_rows = rows("zerlasiran_etable2_single_dose.csv")
    zerla_n = {r["dose_mg"]: int(r["n"]) for r in zerla_rows if r["time_days"] == "7"}
    assert (sum(olpa_n.values()), sum(lepod_n.values()), sum(zerla_n.values())) == (27, 36, 12)
    for source, count in (("Sohn olpasiran", 27), ("Nissen lepodisiran", 36), ("Nissen zerlasiran", 12)):
        require_match(MANUSCRIPT, rf"\| {source}, NCT\d+ \| {count} across", f"source count {source}")

    tolerance_match = require_match(RESULTS, r"75 mg cohorts.*?±([\d.]+) percentage points; for the 225 mg cohort it is ±([\d.]+)", "figure tolerances")
    for value, key in zip(tolerance_match.groups(), (("75", "Japanese"), ("225", "Japanese"))):
        numeric(value, round(float(olpa[key]["auec_reading_tolerance_percent_days"]) / 210, 1), f"Figure tolerance {key}")
    sensitivity = max(abs(float(r["difference_time_averaged_pct_points"]))
                      for r in rows("olpasiran_day57_sensitivity.csv"))
    sensitivity_claim = require_match(RESULTS, r"no more than ([\d.]+) percentage points under the tested alternatives", "day-57 sensitivity")
    numeric(sensitivity_claim.group(1), sensitivity, "Day-57 figure sensitivity")

    print("Manuscript audit passed: 13 AUEC table rows, 7 abstract window values, "
          "10 olpasiran rounded values, key final effects, denominators and tolerances")


if __name__ == "__main__":
    main()
