#!/usr/bin/env python3
"""Audit uncertainty-relevant counts retained in the source-derived CSVs."""

import csv
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def rows(name):
    with (DATA / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def main():
    lepodisiran = rows("lepodisiran_etable4_single_dose.csv")
    flagged = Counter(row["dose_mg"] for row in lepodisiran if row["blq_flag"] == "yes")
    assert len(lepodisiran) == 107
    assert flagged == {"304": 6, "608": 11}, flagged
    assert all(int(row["n"]) == 6 for row in lepodisiran)
    # Legacy n records the dose-group enrollment label, NOT verified visit-specific
    # contributors. Response-dependent follow-up forbids interpreting it as such.

    zerlasiran = rows("zerlasiran_etable2_single_dose.csv")
    assert len(zerlasiran) == 20
    by_dose_day = {(row["dose_mg"], int(row["time_days"])): row for row in zerlasiran}
    assert len(by_dose_day) == len(zerlasiran)
    assert all(int(row["n"]) == (5 if row["dose_mg"] == "300" and int(row["time_days"]) > 150 else 6)
               for row in zerlasiran)
    assert (by_dose_day[("300", 365)]["percent_change"], by_dose_day[("600", 365)]["percent_change"]) == ("-30", "-29")
    assert (by_dose_day[("300", 365)]["error_low"], by_dose_day[("300", 365)]["error_high"]) == ("-51", "-18")
    assert (by_dose_day[("600", 365)]["error_low"], by_dose_day[("600", 365)]["error_high"]) == ("-39", "-7")
    print("Uncertainty inputs checked: 107 lepodisiran visit medians, 17 BLQ flags (304 mg: 6; 608 mg: 11); "
          "lepodisiran n=6 is enrollment only; seven flagged-visit counts are separately source-verified, not all visit counts; "
          "zerlasiran 300 mg n=6 through day 150 and n=5 from day 210; 600 mg n=6 throughout; day-365 IQRs matched")


if __name__ == "__main__":
    main()
