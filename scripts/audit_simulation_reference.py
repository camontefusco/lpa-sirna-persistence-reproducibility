"""Post-hoc numerical audit, not an amendment to the simulation protocol.

Uses quadrature and bisection instead of the runner's analytic integrals and
closed-form roots. Curve definitions and scenario generation remain shared.
"""
import hashlib
import json
from pathlib import Path

from validate_workflow_simulation import (
    build, curves, response, sample, schedules, true_average,
    true_downward_crossings, PROTOCOL_SHA256,
)
from explore_recovery_robustness import average

ROOT = Path(__file__).resolve().parents[1]


def bisect(function, left, right, xtol=1e-11):
    while right-left > xtol:
        midpoint = (left+right)/2
        if function(midpoint) >= 0:
            left = midpoint
        else:
            right = midpoint
    return (left+right)/2


def numerical_average(segments, start, end, knots):
    boundaries = [start]+[t for t in knots if start < t < end]+[end]
    total = 0.
    for left, right in zip(boundaries, boundaries[1:]):
        step = (right-left)/10000
        total += step*sum(response(segments, left+(i+.5)*step) for i in range(10000))
    return total/(end-start)


def run():
    protocol = hashlib.sha256((ROOT/'simulation_validation_protocol.md').read_bytes()).hexdigest()
    assert protocol == PROTOCOL_SHA256
    integral_errors, root_errors, rounding_changes = [], [], []
    root_count = 0
    for segments in curves().values():
        knots = sorted({s[0] for s in segments} | {segments[-1][1]})
        for start, end in ((15., 225.), (15., 365.)):
            area = numerical_average(segments, start, end, knots)
            integral_errors.append(abs(area-true_average(segments, start, end)))
        for times in schedules().values():
            for coverage in ('complete', 'ends_day197', 'starts_day29'):
                exact = sample(segments, times, coverage, 'exact')
                rounded = sample(segments, times, coverage, 'integer_rounded')
                start, end = exact[0][0], exact[-1][0]
                for threshold in (50., 80., 90.):
                    roots = []
                    boundaries = sorted({start, end} | {t for t in knots if start < t < end})
                    for left, right in zip(boundaries, boundaries[1:]):
                        if response(segments, left) >= threshold > response(segments, right):
                            roots.append(bisect(lambda t: response(segments, t)-threshold,
                                                left, right, xtol=1e-11))
                    analytic = true_downward_crossings(segments, threshold, start, end)
                    assert len(roots) == len(analytic)
                    root_count += len(roots)
                    root_errors.extend(abs(a-b) for a, b in zip(roots, analytic))
                for lo, hi in ((15., 225.), (15., 365.)):
                    a, b = average(exact, lo, hi), average(rounded, lo, hi)
                    assert (a is None) == (b is None)
                    if a is not None:
                        rounding_changes.append(abs(a-b))
                        assert abs(a-b) <= .5+1e-10
    assert max(integral_errors) < 1e-6
    assert max(root_errors) < 1e-9
    first = build()
    assert first == build(), 'In-memory repeat not deterministic'
    tr, ar, summary, checks = first
    # Check that persisted CSV values are exactly the runner's current output.
    import csv
    for filename, rows in (('synthetic_threshold_evaluations.csv', tr),
                           ('synthetic_average_evaluations.csv', ar),
                           ('synthetic_summary.csv', summary)):
        with (ROOT/'outputs/validation/simulation'/filename).open() as handle:
            stored = list(csv.DictReader(handle))
        assert stored == [{k: '' if v is None else str(v) for k, v in r.items()} for r in rows], filename
    return dict(
        audit='post_hoc_numerical_reference_check', protocol_sha256=protocol,
        analytic_integrals_checked=len(integral_errors),
        maximum_integral_difference_pp=max(integral_errors),
        analytic_roots_checked=root_count, maximum_root_difference_days=max(root_errors),
        supported_exact_rounded_pairs=len(rounding_changes),
        maximum_rounding_only_average_change_pp=max(rounding_changes),
        stored_csv_rows_verified=len(tr)+len(ar)+len(summary),
        repeated_build_identical=True, original_checks=checks,
        limits=['Shared curve definitions and sampling code',
                'No independent implementation of the entire workflow',
                'No clinical or extraction validation',
                'The 0.5 percentage-point bound concerns rounding of the same sampled curve, not error against continuous truth'])


if __name__ == '__main__':
    result = run()
    destination = ROOT/'outputs/validation/simulation/posthoc_reference_audit.json'
    destination.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
