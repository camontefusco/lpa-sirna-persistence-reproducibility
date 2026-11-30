#!/usr/bin/env python3
"""Prespecified deterministic synthetic tests; no clinical observations or fitting."""
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics

from explore_recovery_robustness import average, threshold_result

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_SHA256 = '42de1dde4cccd086c01d60c152be9a40e8c3ab8cb1e754d994657850e93f9be9'
OUT = ROOT/'outputs/validation/simulation'


def curves():
    """Segments: start, end, type, initial response, slope or decay rate."""
    rise = (0., 30., 'linear', 0., 95/30)
    return {
        'linear_recovery': [rise, (30., 30+95/.3, 'linear', 95., -.3),
                            (30+95/.3, 365., 'linear', 0., 0.)],
        'exponential_90': [rise, (30., 365., 'exponential', 95., math.log(2)/90)],
        'exponential_240': [rise, (30., 365., 'exponential', 95., math.log(2)/240)],
        'plateau_then_recovery': [rise, (30., 240., 'linear', 95., 0.),
                                  (240., 365., 'exponential', 95., math.log(2)/120)],
        'low_peak': [(0., 30., 'linear', 0., 70/30),
                     (30., 365., 'exponential', 70., math.log(2)/90)],
        'brief_dip': [(a,b,'linear',x,(y-x)/(b-a)) for (a,x),(b,y) in zip(
            [(0.,0.),(30.,95.),(130.,70.),(142.,45.),(154.,70.),(250.,30.)],
            [(30.,95.),(130.,70.),(142.,45.),(154.,70.),(250.,30.),(365.,10.)])],
    }


def value(segment, time):
    a, _, kind, initial, rate = segment
    return initial+rate*(time-a) if kind == 'linear' else initial*math.exp(-rate*(time-a))


def response(segments, time):
    for segment in segments:
        if segment[0] <= time <= segment[1]:
            return value(segment, time)
    raise ValueError('Outside synthetic domain')


def true_average(segments, start, end):
    total = 0.
    for segment in segments:
        a,b,kind,initial,rate = segment
        lo,hi = max(a,start),min(b,end)
        if lo >= hi:
            continue
        if kind == 'linear':
            total += initial*(hi-lo)+rate*((hi-a)**2-(lo-a)**2)/2
        else:
            total += initial*(math.exp(-rate*(lo-a))-math.exp(-rate*(hi-a)))/rate
    return total/(end-start)


def true_downward_crossings(segments, threshold, start, end):
    found = []
    for segment in segments:
        a,b,kind,initial,rate = segment
        lo,hi = max(a,start),min(b,end)
        if lo >= hi:
            continue
        x,y = value(segment,lo),value(segment,hi)
        if x >= threshold > y:
            crossing = lo+(threshold-x)/rate if kind == 'linear' else a+math.log(initial/threshold)/rate
            found.append(crossing)
    return found


def true_status(segments, threshold, start, end):
    knots = [start,end]+[s[0] for s in segments if start < s[0] < end]
    if max(response(segments,t) for t in knots) < threshold:
        return 'not_reached'
    if response(segments,end) >= threshold:
        return 'at_or_above_at_final'
    return 'crossed' if true_downward_crossings(segments,threshold,start,end) else 'not_reached'


def schedules():
    result = {name: sorted(set(map(float,range(0,366,step)))|{365.})
              for name,step in (('weekly',7),('monthly',30),('sparse_60_day',60))}
    result['source_like_irregular'] = list(map(float,(0,7,14,30,60,90,150,210,270,330,365)))
    return result


def sample(segments, times, coverage, precision):
    if coverage == 'ends_day197':
        times = sorted({t for t in times if t < 197}|{197.})
    elif coverage == 'starts_day29':
        times = sorted({t for t in times if t > 29}|{29.})
    elif coverage != 'complete':
        raise ValueError(coverage)
    def report(t):
        v = response(segments,t)
        return v if precision == 'exact' else float(math.floor(v+.5))
    return [(t,report(t)) for t in times]


def write_csv(path, rows):
    with path.open('w',newline='') as handle:
        writer = csv.DictWriter(handle,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def build():
    threshold_rows,area_rows = [],[]
    checks = {'unsupported_windows_withheld': 0, 'unrounded_monotonic_brackets_checked': 0}
    for name,segments in curves().items():
        for schedule,times in schedules().items():
            for coverage in ('complete','ends_day197','starts_day29'):
                for precision in ('exact','integer_rounded'):
                    points = sample(segments,times,coverage,precision)
                    identity = dict(evidence='synthetic_not_clinical',curve=name,schedule=schedule,
                                    coverage=coverage,precision=precision,n_visits=len(points))
                    for start,end in ((15.,225.),(15.,365.)):
                        estimate = average(points,start,end)
                        supported = points[0][0] <= start and points[-1][0] >= end
                        assert (estimate is not None) == supported
                        if not supported:
                            checks['unsupported_windows_withheld'] += 1
                        truth = true_average(segments,start,end)
                        area_rows.append(dict(identity,start_day=start,end_day=end,
                            coverage_supported=supported,true_average_pct=truth,
                            estimated_average_pct=estimate,
                            signed_error_pp=None if estimate is None else estimate-truth,
                            absolute_error_pp=None if estimate is None else abs(estimate-truth)))
                    for threshold in (50.,80.,90.):
                        status,estimate,left,right = threshold_result(points,threshold)
                        true_found = true_downward_crossings(segments,threshold,points[0][0],points[-1][0])
                        reference_status = true_status(segments,threshold,points[0][0],points[-1][0])
                        comparable_status = {'interpolated':'crossed',
                            'unobserved_through_final':'at_or_above_at_final',
                            'not_reached':'not_reached'}[status]
                        truth = true_found[-1] if true_found else None
                        error = None if estimate == '' or truth is None else estimate-truth
                        containment = None if estimate == '' or truth is None else left-1e-9 <= truth <= right+1e-9
                        peak = max(range(len(points)),key=lambda i:points[i][1])
                        observed_count = sum(x >= threshold > y for (_,x),(_,y) in
                                             zip(points[peak:],points[peak+1:]))
                        if precision == 'exact' and name != 'brief_dip' and containment is not None:
                            assert containment, (identity,threshold)
                            checks['unrounded_monotonic_brackets_checked'] += 1
                        threshold_rows.append(dict(identity,threshold_pct=threshold,
                            observed_status=status,continuous_status=reference_status,
                            status_agrees=comparable_status==reference_status,true_last_crossing_day=truth,
                            estimated_crossing_day=None if estimate=='' else estimate,
                            bracket_left_day=None if left=='' else left,
                            bracket_right_day=None if right=='' else right,
                            bracket_width_days=None if left=='' else right-left,
                            true_crossing_in_observed_bracket=containment,
                            signed_error_days=error,absolute_error_days=None if error is None else abs(error),
                            true_downward_crossings=len(true_found),observed_downward_crossings=observed_count,
                            missed_downward_crossings=max(0,len(true_found)-observed_count)))
    assert len(threshold_rows)==432 and len(area_rows)==288
    # Exactness check uses all vertices of a piecewise-linear curve.
    segments=curves()['brief_dip']
    vertices=sorted({s[0] for s in segments}|{segments[-1][1]})
    points=[(t,response(segments,t)) for t in vertices]
    assert abs(average(points,15,225)-true_average(segments,15,225)) < 1e-9
    for threshold in (50.,80.,90.):
        assert abs(threshold_result(points,threshold)[1]-true_downward_crossings(segments,threshold,0,365)[-1]) < 1e-9
    checks['vertex_sampled_piecewise_linear_exactness'] = 'passed at 1e-9 tolerance'
    summaries=[]
    for schedule in schedules():
        for precision in ('exact','integer_rounded'):
            tr=[r for r in threshold_rows if r['schedule']==schedule and r['precision']==precision]
            ar=[r for r in area_rows if r['schedule']==schedule and r['precision']==precision]
            te=[r['absolute_error_days'] for r in tr if r['absolute_error_days'] is not None]
            ae=[r['absolute_error_pp'] for r in ar if r['absolute_error_pp'] is not None]
            summaries.append(dict(schedule=schedule,precision=precision,
                threshold_evaluations=len(tr),comparable_crossings=len(te),
                median_absolute_crossing_error_days=statistics.median(te),
                maximum_absolute_crossing_error_days=max(te),
                observed_vs_continuous_status_disagreements=sum(not r['status_agrees'] for r in tr),
                brackets_excluding_true_crossing=sum(r['true_crossing_in_observed_bracket'] is False for r in tr),
                threshold_evaluations_with_missed_crossings=sum(r['missed_downward_crossings']>0 for r in tr),
                supported_averages=len(ae),median_absolute_average_error_pp=statistics.median(ae),
                maximum_absolute_average_error_pp=max(ae)))
    return threshold_rows,area_rows,summaries,checks


def main():
    protocol=ROOT/'simulation_validation_protocol.md'
    actual=hashlib.sha256(protocol.read_bytes()).hexdigest()
    if actual != PROTOCOL_SHA256:
        raise RuntimeError('Protocol changed; record an amendment before rerunning')
    threshold_rows,area_rows,summaries,checks=build()
    OUT.mkdir(parents=True,exist_ok=True)
    write_csv(OUT/'synthetic_threshold_evaluations.csv',threshold_rows)
    write_csv(OUT/'synthetic_average_evaluations.csv',area_rows)
    write_csv(OUT/'synthetic_summary.csv',summaries)
    report=dict(evidence='synthetic_not_clinical',protocol_sha256=actual,
        design='144 deterministic scenarios, no random draws or fitted clinical parameters',
        threshold_evaluations=len(threshold_rows),average_evaluations=len(area_rows),checks=checks,
        summaries=summaries,
        limits=['specified curves only','no patient variability','no BLQ or attrition model',
                'no independent source extraction','no validated clinical utility'])
    (OUT/'synthetic_validation_report.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    lines = ['# Supplementary Material 2 Controlled workflow validation',
        'All curves and measurements in this supplement are synthetic. They are not additional clinical data.',
        '## Question and fixed design',
        'I tested how visit spacing, incomplete coverage and integer rounding affect the existing '
        'crossing and average calculations when the continuous response is known. Six specified '
        'curves, four sampling schedules, three coverage settings and two precision settings gave '
        '144 deterministic scenarios. There were no random draws or fitted clinical parameters. '
        'The local protocol was saved before implementation and execution, not externally preregistered.',
        'The six curves represent linear recovery, exponential recovery with 90- or 240-day '
        'post-peak half-times, a plateau to day 240 followed by recovery, a 70% peak, and a brief '
        'dip followed by a rebound. Other peaks are 95% at day 30. Schedules were weekly, '
        '30-day, 60-day and source-like irregular visits. Coverage was complete, ended at day 197 '
        'or began at day 29. Reporting was exact or rounded to the nearest integer. The complete '
        'protocol defines the curve equations, vertices and endpoint rules.',
        'I evaluated 50%, 80% and 90% thresholds and averages over days 15-225 and 15-365. '
        'The existing average() and threshold_result() functions were compared with exact '
        'continuous-curve integrals and crossing times. All 432 threshold evaluations and 288 '
        'averaging evaluations are retained in separate CSV files.',
        '## Results',
        'All 192 unsupported averaging windows returned no estimate. All 132 evaluated '
        'unrounded monotonic crossing brackets contained the known crossing. Sampling a '
        'piecewise-linear curve at all its vertices reproduced its area and crossings within '
        '1e-9 numerical tolerance. These are calculation checks, not clinical acceptance criteria.',
        '| Schedule | Precision | Maximum crossing error days | Maximum average error percentage points | Status disagreements |',
        '| --- | --- | --- | --- | --- |']
    for row in summaries:
        lines.append(f"| {row['schedule'].replace('_',' ')} | {row['precision'].replace('_',' ')} | "
                     f"{row['maximum_absolute_crossing_error_days']:.2f} | "
                     f"{row['maximum_absolute_average_error_pp']:.2f} | "
                     f"{row['observed_vs_continuous_status_disagreements']} / 54 |")
    lines += [
        'Maximum errors are calculated only where both a numerical estimate and a reference '
        'crossing/average exist. Missing estimates are not counted as zero error. The schedules '
        'can yield different numbers of estimable crossings. Each precision/schedule group has '
        '54 threshold evaluations and 12 supported averages. Coverage scenarios reuse the same '
        'underlying curves; these are not independent experiments or population error rates.',
        'The largest exact-value crossing error was 19.51 days for the plateau curve sampled '
        'at irregular visits. The true 90% crossing was day 249.36, but linear interpolation '
        'between days 210 and 270 gave day 229.85. Its observed 60-day bracket still contained '
        'the true crossing. A broad correct bracket therefore does not make its interpolated '
        'date accurate.',
        'The 60-day schedule missed some true peaks: observed and continuous status differed '
        'in 10 of 54 threshold evaluations under each precision setting. This means a threshold '
        'not reached at observed visits is not necessarily a threshold never reached. Monthly '
        'and irregular sampling also missed the brief dip in selected scenarios.',
        'Integer rounding caused 21 observed brackets across the fixed design to exclude '
        'their exact continuous crossing, including 11 with weekly sampling. Rounding a visit '
        'to exactly the threshold can move the selected bracket. Observed brackets describe '
        'reported values and must not be presented as statistical coverage intervals. Rounding '
        'did not invariably worsen each error: partial cancellation occurred in some scenarios.',
        '## Figure V1 Sampling and precision examples',
        'Panel A shows a plateau with an irregularly sampled crossing. Panel B shows a brief '
        'dip that monthly samples miss. Panels C and D show maximum absolute errors by '
        'schedule and reporting precision, not uncertainty intervals or clinical error rates.',
        '![Synthetic response and error diagnostics](synthetic_validation.png)',
        '## Reproduction and limitations',
        'Run python scripts/validate_workflow_simulation.py, then python '
        'scripts/plot_workflow_validation.py. The calculation uses the Python standard library; '
        'the figure uses Matplotlib. The runner checks the saved protocol hash before execution. '
        'CSV files retain every scenario and its status, bracket, error and known reference value.',
        'These specified curves do not represent the distribution of patient responses. '
        'No patient variability, assay BLQ mechanism, response-dependent attrition or reader '
        'disagreement was modelled. Results do not establish independent extraction accuracy, '
        'clinical usefulness, an optimal sampling schedule or suitability for dosing decisions. '
        'The exercise evaluates defined computational behaviour, not an externally validated '
        'pharmacodynamic model.',
        f'Protocol SHA-256: {actual}.']
    figure_index=lines.index('## Figure V1 Sampling and precision examples')
    limits_index=lines.index('## Reproduction and limitations')
    lines=lines[:figure_index]+lines[limits_index:]+lines[figure_index:limits_index]
    (OUT/'synthetic_validation_report.md').write_text('\n\n'.join(lines).replace('|\n\n|','|\n|')+'\n')
    print(json.dumps(report,indent=2))


if __name__ == '__main__':
    main()
