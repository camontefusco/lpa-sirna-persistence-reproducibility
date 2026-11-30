"""Validate the repository's tabular evidence files.

This is intentionally a structural/provenance check, not a scientific
judgment about whether a reported value is biologically plausible.
"""

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read_csv(path: Path):
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        if not reader.fieldnames:
            raise ValueError(f"{path}: missing header")
        for line_number, row in enumerate(rows, start=2):
            if None in row:
                raise ValueError(f"{path}:{line_number}: too many fields")
            if any(value is None for value in row.values()):
                raise ValueError(f"{path}:{line_number}: missing field")
        return reader.fieldnames, rows


def require_columns(path: Path, columns):
    fields, rows = read_csv(path)
    missing = set(columns) - set(fields)
    if missing:
        raise ValueError(f"{path}: missing columns: {sorted(missing)}")
    return rows


def main():
    checks = {
        "data/cohort_inventory.csv": ["drug", "trial_id", "publication", "doi"],
        "data/pd_longitudinal.csv": ["drug", "trial_id", "time_days"],
        "data/olpasiran_public_bounds.csv": [
            "drug", "trial_id", "metric", "value", "observation_type", "source"
        ],
        "data/lepodisiran_etable4_single_dose.csv": [
            "drug", "trial_id", "dose_mg", "time_days", "lp_a_change_pct",
            "summary_statistic", "source_page",
        ],
        "data/lepodisiran_metrics.csv": [
            "drug", "trial_id", "dose_mg", "emax_reduction",
            "auec_reduction_days", "right_censored_thresholds",
        ],
        "data/olpasiran_sohn_figure3_pixels.csv": [
            "drug", "trial_id", "dose_mg", "population", "time_days",
            "pixel_x", "pixel_y", "digitization_uncertainty_pp",
        ],
        "data/olpasiran_sohn_figure3_digitized.csv": [
            "drug", "trial_id", "dose_mg", "population", "time_days",
            "lpa_percent_change_digitized",
        ],
        "data/olpasiran_sohn_figure3_metrics.csv": [
            "drug", "trial_id", "dose_mg", "population", "evidence_type",
            "auec_day15_to225_percent_days", "t90_final_status",
        ],
        "data/olpasiran_sohn_figure3_color_check.csv": [
            "dose_mg", "population", "time_days", "delta_pixels",
            "color_score", "review_flag",
        ],
        "data/olpasiran_sohn_figure3_marker_review.csv": [
            "drug", "trial_id", "dose_mg", "population", "time_days",
            "first_pass_y", "revised_y", "review_status",
        ],
        "data/common_window_auec_day15_225.csv": [
            "drug", "trial_id", "dose_mg", "summary_statistic",
            "evidence_type", "coverage_status", "auec_day15_225_percent_days",
        ],
        "data/olpasiran_day57_sensitivity.csv": [
            "drug", "trial_id", "dose_mg", "population", "time_days",
            "difference_percent_days", "difference_time_averaged_pct_points",
        ],
    }
    total = 0
    for relative_path, columns in checks.items():
        path = ROOT / relative_path
        rows = require_columns(path, columns)
        total += len(rows)
        for row in rows:
            if not row["drug"].strip() or not row["trial_id"].strip():
                raise ValueError(f"{path}: blank drug or trial_id")
            if "source" in row and not row["source"].strip():
                raise ValueError(f"{path}: blank source")
    print(f"Validated {len(checks)} files and {total} rows")


if __name__ == "__main__":
    main()
