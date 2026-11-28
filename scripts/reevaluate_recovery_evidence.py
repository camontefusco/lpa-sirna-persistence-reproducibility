#!/usr/bin/env python3
"""Post-hoc estimand diagnostics; no input edits, IPD inference or fitted biology."""
import argparse
import hashlib
import json
from pathlib import Path
from explore_recovery_robustness import curves, average, threshold_result

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'data/recovery_reevaluation.json'


def step_average(points, start, end, side):
    """Boundary-linear, interior endpoint-step stress, not an uncertainty bound."""
    if side not in ('left','right') or end <= start:
        raise ValueError('Use left/right with a positive window length')
    if points[0][0] > start or points[-1][0] < end:
        return None
    knots = [(t,v) for t,v in points if start < t < end]
    for boundary in (start,end):
        for (a,x),(b,y) in zip(points,points[1:]):
            if a <= boundary <= b:
                knots.append((boundary,x+(y-x)*(boundary-a)/(b-a)))
                break
    knots.sort()
    return sum((b-a)*(x if side == 'left' else y)
               for (a,x),(b,y) in zip(knots,knots[1:]))/(end-start)


def build():
    groups = curves()
    grid = []
    z = {k[1]:v for k,v in groups.items() if k[0] == 'zerlasiran'}
    for threshold in range(35,100,5):
        a,b = (threshold_result(z[d],threshold) for d in ('300','600'))
        statuses = [
            'at_observed_visit' if result[1] != '' and any(
                abs(t-result[1]) < 1e-9 and v == threshold for t,v in z[d]) else result[0]
            for d,result in zip(('300','600'),(a,b))]
        grid.append({'threshold_pct':threshold,'status_300':statuses[0],'status_600':statuses[1],
                     'crossing_300_day':a[1],'crossing_600_day':b[1],
                     'difference_300_minus_600_day':a[1]-b[1] if a[1] != '' and b[1] != '' else None})
    windows = []
    for key,points in groups.items():
        for end in (150,169,225):
            linear = average(points,15,end)
            left,right = (step_average(points,15,end,side) for side in ('left','right'))
            windows.append({'drug':key[0],'dose_mg':key[1],'population':key[2],
                            'statistic':key[3],'start_day':15,'end_day':end,
                            'linear_average_pct':linear,'left_step_average_pct':left,
                            'right_step_average_pct':right,
                            'left_minus_linear_pp':None if linear is None else left-linear,
                            'right_minus_linear_pp':None if linear is None else right-linear})
    inputs = ['olpasiran_sohn_figure3_pixels.csv','lepodisiran_etable4_single_dose.csv',
              'zerlasiran_etable2_single_dose.csv']
    return {'scope':'post_hoc_stored_aggregate_diagnostics_not_independent_source_validation',
            'interpretation':'Calendar windows are different estimands; step scenarios are not confidence bounds. '
            'Days 150/169 do not establish complete or fixed contributor sets. No participant outcomes imputed.',
            'input_sha256':{n:hashlib.sha256((ROOT/'data'/n).read_bytes()).hexdigest() for n in inputs},
            'zerlasiran_threshold_grid':grid,'window_and_interpolation_diagnostics':windows}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    content=json.dumps(build(),indent=2,allow_nan=False)+'\n'
    if args.check:
        assert OUT.read_text() == content, 'Reevaluation output is stale'
        print('Verified 13 thresholds, 39 cohort/windows and three source-input hashes')
    else:
        OUT.write_text(content)
        print('Wrote',OUT)


if __name__ == '__main__': main()
