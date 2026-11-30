#!/usr/bin/env python3
"""Compare extracted cohort CSVs with the two supplied supplement table pages.

Requires Poppler's pdftotext and locally obtained PDFs; does not copy PDFs.
This check covers lepodisiran eTable 4 medians/BLQ markers and zerlasiran
eTable 2 median levels, percent changes and percent-change IQRs.
"""

import argparse
import csv
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
LEPO_PDF = "joi230131supp3_prod_1701196141.30252.pdf"
ZERLA_PDF = "joi240041supp3_prod_1714681228.3283.pdf"
TOKEN = re.compile(r"(-?\d+(?:\.\d+)?)\s*\([^)]*\)\s*(a)?")
Z_TOKEN = re.compile(r"(-?\d+)\s*\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)")


def page_text(path, page):
    return subprocess.check_output(
        ["pdftotext", "-f", str(page), "-l", str(page), "-layout", str(path), "-"],
        text=True,
    )


def rows(name):
    with (DATA / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def audit_lepodisiran(text, errors):
    sections = (
        (2, 4, 8, 15, 22, 29, 43),
        (57, 71, 85, 113, 141, 169, 197),
        (225, 253, 281, 309, 337),
    )
    section = -1
    parsed = {}
    for line in text.splitlines():
        if re.match(r"^\s*Day\s+(2|57|225)\s+Day\s+", line):
            section += 1
            continue
        match = re.match(r"^\s*(4|12|32|96|304|608) mg \(n=6\)\s+(.+)$", line)
        if not match:
            continue
        if section not in (0, 1, 2):
            errors.append(f"Lepodisiran row outside table section: {line.strip()}")
            continue
        dose, cells = match.groups()
        tokens = list(TOKEN.finditer(cells))
        # All NA cells on this page occur after reported values in a row.
        if len(tokens) > len(sections[section]):
            errors.append(f"Too many lepodisiran cells for {dose} mg section {section}")
        for day, token in zip(sections[section], tokens):
            key = (dose, str(day))
            if key in parsed:
                errors.append(f"Duplicate lepodisiran source cell: {key}")
            parsed[key] = (float(token.group(1)), "yes" if token.group(2) else "no")
    extracted = {(r["dose_mg"], r["time_days"]): r for r in rows("lepodisiran_etable4_single_dose.csv")}
    if set(parsed) != set(extracted):
        errors.append(f"Lepodisiran cell-key mismatch: source-only={sorted(set(parsed)-set(extracted))}; "
                      f"CSV-only={sorted(set(extracted)-set(parsed))}")
    for key in sorted(set(parsed) & set(extracted)):
        value, blq = parsed[key]
        row = extracted[key]
        if float(row["lp_a_change_pct"]) != value:
            errors.append(f"Lepodisiran {key}: source median {value}, CSV {row['lp_a_change_pct']}")
        if row["blq_flag"] != blq:
            errors.append(f"Lepodisiran {key}: source BLQ {blq}, CSV {row['blq_flag']}")
    return len(parsed)


def audit_zerlasiran(text, errors):
    parsed = {}
    lines = text.splitlines()
    for index, line in enumerate(lines):
        day_match = re.search(r"\bDay\s+(7|14|30|60|90|120|150|180|210|270|330|365)(?:a|\b)", line)
        if not day_match:
            continue
        day = day_match.group(1)
        # In the extracted layout, the day label is aligned with the
        # Absolute-change row; its Value row precedes it.
        if index == 0 or index + 1 >= len(lines) or "Value" not in lines[index - 1] or "Percent change" not in lines[index + 1]:
            errors.append(f"Zerlasiran day {day}: unexpected PDF text layout")
            continue
        levels = Z_TOKEN.findall(lines[index - 1])
        changes = Z_TOKEN.findall(lines[index + 1])
        if not levels and not changes:  # Explicit NA visits (days 120/180).
            continue
        if len(levels) < 2 or len(changes) < 2:
            errors.append(f"Zerlasiran day {day}: incomplete source cell extraction")
            continue
        for dose, level, change in zip(("300", "600"), levels[:2], changes[:2]):
            parsed[(dose, day)] = {"level": int(level[0]), "change": tuple(map(int, change))}
    extracted = {(r["dose_mg"], r["time_days"]): r for r in rows("zerlasiran_etable2_single_dose.csv")}
    if set(parsed) != set(extracted):
        errors.append(f"Zerlasiran cell-key mismatch: source-only={sorted(set(parsed)-set(extracted))}; "
                      f"CSV-only={sorted(set(extracted)-set(parsed))}")
    for key in sorted(set(parsed) & set(extracted)):
        source = parsed[key]
        row = extracted[key]
        if "level" not in source or "change" not in source:
            errors.append(f"Zerlasiran {key}: incomplete source parse")
            continue
        if int(row["median_lpa_nmoll"]) != source["level"]:
            errors.append(f"Zerlasiran {key}: level source {source['level']}, CSV {row['median_lpa_nmoll']}")
        for field, value in zip(("percent_change", "error_low", "error_high"), source["change"]):
            if int(row[field]) != value:
                errors.append(f"Zerlasiran {key}: {field} source {value}, CSV {row[field]}")
    return len(parsed)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path, help="Directory holding the source PDFs")
    args = parser.parse_args()
    errors = []
    lepod_count = audit_lepodisiran(page_text(args.source_dir / LEPO_PDF, 10), errors)
    zerla_count = audit_zerlasiran(page_text(args.source_dir / ZERLA_PDF, 4), errors)
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Source tables match extracted CSVs: {lepod_count} lepodisiran medians/BLQ flags; "
          f"{zerla_count} zerlasiran visit-dose rows")


if __name__ == "__main__":
    main()
