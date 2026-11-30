#!/usr/bin/env python3
"""Prepare a blank reader file or compare a locked, separately obtained read.

No adjudication, source replacement, clinical uncertainty or blinding validation
is performed. JSON outputs are deliberately separate from primary analysis inputs.
"""
import argparse
import csv
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DAYS = (15, 29, 57, 85, 113, 155, 225)
COHORTS = (("3", "Japanese"), ("9", "Japanese"), ("75", "Japanese"),
           ("75", "non-Japanese"), ("225", "Japanese"))
KEYS = {(dose, population, day) for dose, population in COHORTS for day in DAYS}


def number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("Coordinates and tolerances must be finite JSON numbers")
    return float(value)


def template(mode='independent_reader'):
    if mode not in ('independent_reader', 'author_repeat'):
        raise ValueError('Unknown reading mode')
    result = {
        "reader_id": "", "software_and_version": "", "display_scaling": "",
        "locked_at_iso8601": "", "unexposed_to_first_read": False,
        "source_sha256": "", "image_description": "",
        "calibration": {"zero_change_y": None, "minus_100_change_y": None,
                        "day_x": {str(day): None for day in DAYS}},
        "points": [{"dose_mg": dose, "population": population, "time_days": day,
                    "status": "pending", "pixel_x": None, "pixel_y": None,
                    "reading_tolerance_pp": None, "note": ""}
                   for dose, population in COHORTS for day in DAYS]}
    if mode == 'author_repeat':
        result.update(reading_mode=mode, prior_exposure_acknowledged=False,
                      previous_values_not_consulted_during_read=False,
                      reading_started_at_iso8601='', break_description='',
                      prior_extraction_history='')
    return result


def validate(read):
    for field in ("reader_id", "software_and_version", "display_scaling", "image_description"):
        if not isinstance(read.get(field), str) or not read[field].strip():
            raise ValueError(f"Reader metadata missing: {field}")
    stamp = datetime.fromisoformat(read["locked_at_iso8601"].replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("Lock timestamp must include a timezone")
    mode = read.get('reading_mode', 'independent_reader')
    if mode == 'independent_reader':
        if read.get("unexposed_to_first_read") is not True:
            raise ValueError("Reader must explicitly attest no exposure to first-read values")
    elif mode == 'author_repeat':
        if read.get('unexposed_to_first_read') is not False:
            raise ValueError('Author repeat must not claim no prior exposure')
        for field in ('prior_exposure_acknowledged', 'previous_values_not_consulted_during_read'):
            if read.get(field) is not True:
                raise ValueError(f'Author repeat attestation required: {field}')
        for field in ('break_description', 'prior_extraction_history'):
            if not isinstance(read.get(field), str) or not read[field].strip():
                raise ValueError(f'Author repeat metadata missing: {field}')
        start = datetime.fromisoformat(read['reading_started_at_iso8601'].replace('Z', '+00:00'))
        if start.tzinfo is None or start > stamp:
            raise ValueError('Reading start must have a timezone and precede the lock')
    else:
        raise ValueError('Unknown reading mode')
    with (ROOT / 'sources_manifest.csv').open(newline='') as handle:
        expected_hash = next(r['sha256'] for r in csv.DictReader(handle)
                             if r['filename'] == 'showPdf.pdf')
    if read.get('source_sha256') != expected_hash:
        raise ValueError("Source hash differs from the recorded source PDF")
    calibration = read['calibration']
    zero, lower = number(calibration['zero_change_y']), number(calibration['minus_100_change_y'])
    if lower <= zero:
        raise ValueError("Image coordinates must increase downward: -100% below 0%")
    xs = [number(calibration['day_x'][str(day)]) for day in DAYS]
    if any(b <= a for a, b in zip(xs, xs[1:])):
        raise ValueError("Visit x anchors must strictly increase")
    found = {}
    for p in read['points']:
        key = (p['dose_mg'], p['population'], p['time_days'])
        if key not in KEYS or key in found:
            raise ValueError(f"Unexpected or duplicate point: {key}")
        status = p.get('status')
        if status not in ('read', 'ambiguous', 'unreadable'):
            raise ValueError(f"Incomplete point: {key}")
        if status != 'read' and not p.get('note', '').strip():
            raise ValueError(f"Explain ambiguity/exclusion: {key}")
        if status == 'read':
            number(p['pixel_x'])
            p = dict(p, reduction_pct=(number(p['pixel_y']) - zero) * 100 / (lower - zero))
            if number(p['reading_tolerance_pp']) < 0:
                raise ValueError("Negative reading tolerance")
        found[key] = p
    if set(found) != KEYS:
        raise ValueError("All 35 planned points must be present, including exclusions")
    return found


def metrics(points):
    ordered = sorted(points)
    return {
        'observed_emax_pct': max(v for _, v in ordered),
        'final_reduction_pct': ordered[-1][1],
        'auec_percent_days': sum((b-a)*(x+y)/2 for (a,x),(b,y) in zip(ordered, ordered[1:])),
        'final_at_or_above': {str(t): ordered[-1][1] >= t for t in (50,80,90)},
        'last_observed_at_or_above_day': {
            str(t): max((day for day, value in ordered if value >= t), default=None)
            for t in (50,80,90)}}


def compare(read, digest):
    second = validate(read)
    with (ROOT / 'data/olpasiran_sohn_figure3_pixels.csv').open(newline='') as handle:
        first = {(r['dose_mg'], r['population'], int(r['time_days'])): r
                 for r in csv.DictReader(handle)}
    assert set(first) == KEYS
    results, cohorts = [], []
    for key in sorted(KEYS):
        p, original = second[key], first[key]
        base = {'dose_mg': key[0], 'population': key[1], 'time_days': key[2],
                'second_status': p['status']}
        if p['status'] == 'read':
            v1 = (float(original['pixel_y']) - 128) * 100 / 451
            v2 = p['reduction_pct']
            delta = v2 - v1
            results.append(dict(base, first_reduction_pct=v1, second_reduction_pct=v2,
                                signed_difference_pp=delta, absolute_difference_pp=abs(delta),
                                exceeds_sum_reading_tolerances=abs(delta) >
                                float(original['digitization_uncertainty_pp']) + p['reading_tolerance_pp']))
        else:
            results.append(dict(base, note=p['note'], requires_adjudication=True))
    for dose, population in COHORTS:
        paired = [r for r in results if (r['dose_mg'], r['population']) == (dose, population)]
        base = {'dose_mg': dose, 'population': population}
        if any(r['second_status'] != 'read' for r in paired):
            cohorts.append(dict(base, status='incomplete_no_imputation'))
            continue
        m1 = metrics([(r['time_days'], r['first_reduction_pct']) for r in paired])
        m2 = metrics([(r['time_days'], r['second_reduction_pct']) for r in paired])
        delta = m2['auec_percent_days'] - m1['auec_percent_days']
        cohorts.append(dict(base, status='complete', first=m1, second=m2,
                            auec_difference_percent_days=delta,
                            time_average_difference_pp=delta/210,
                            threshold_status_changed=(m1['final_at_or_above'] != m2['final_at_or_above'] or
                                m1['last_observed_at_or_above_day'] != m2['last_observed_at_or_above_day']),
                            requires_human_adjudication=True))
    mode = read.get('reading_mode', 'independent_reader')
    return {'reading_mode': mode,
            'verification_scope': ('Non-independent author repeat; no genuine blinding or '
                                   'inter-reader validation established.' if mode == 'author_repeat'
                                   else 'Separately obtained reader comparison; independence is self-reported.'),
            'repeat_metadata': {k: read[k] for k in (
                'reading_started_at_iso8601', 'break_description', 'prior_extraction_history',
                'prior_exposure_acknowledged', 'previous_values_not_consulted_during_read') if k in read},
            'reader_file_sha256': digest, 'reader_id': read['reader_id'],
            'reader_lock_timestamp': read['locked_at_iso8601'],
            'warning': 'Reader attestation and hash do not independently prove blinding or timing. '
                       'No primary inputs were replaced; all cohort metric differences require review. '
                       'Reading tolerances are heuristic, not statistical limits.',
            'points': results, 'cohorts': cohorts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--template', action='store_true')
    parser.add_argument('--mode', choices=('independent_reader', 'author_repeat'),
                        help='Template only; comparison mode is recorded in the locked input')
    parser.add_argument('--read', type=Path)
    parser.add_argument('--locked-sha256')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Output exists; choose a new path to preserve the audit trail')
    if args.template:
        if args.read or args.locked_sha256:
            parser.error('Template mode does not accept a reader file or lock hash')
        result = template(args.mode or 'independent_reader')
    else:
        if args.mode:
            parser.error('--mode is template-only; do not relabel a locked reading')
        if not args.read or not args.locked_sha256:
            parser.error('Comparison requires --read and a separately recorded --locked-sha256')
        raw = args.read.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != args.locked_sha256:
            parser.error('Reader file changed since the supplied lock hash')
        result = compare(json.loads(raw), digest)
    with args.output.open('x', encoding='utf-8') as handle:
        json.dump(result, handle, indent=2, allow_nan=False)
        handle.write('\n')
    print(f'Wrote {args.output}')


if __name__ == '__main__':
    main()
