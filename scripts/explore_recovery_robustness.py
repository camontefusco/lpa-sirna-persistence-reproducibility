#!/usr/bin/env python3
"""Post-hoc shape/deletion diagnostics; never replace primary extracted inputs.

Standard-library PAVA uses equal weight per observed post-peak visit, not
participant counts or inverse variances. Envelope transforms are deterministic
shape stresses, not confidence or biological bounds. No olpasiran crossing
times are interpolated. All numerical outputs are derived, not observations.
"""
import csv
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ('raw', 'pava_equal_visit', 'cumulative_min', 'reverse_cumulative_max')


def read(name):
    with (ROOT/'data'/name).open(newline='', encoding='utf-8') as handle:
        return list(csv.DictReader(handle))


def write(name, rows):
    assert rows
    with (ROOT/'data'/name).open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def pava_decreasing(values):
    """Equal-weight least-squares decreasing isotonic fit by adjacent pooling."""
    blocks = []
    for value in values:
        blocks.append([float(value), 1])
        while len(blocks) > 1 and blocks[-2][0]/blocks[-2][1] < blocks[-1][0]/blocks[-1][1]:
            right = blocks.pop()
            blocks[-1][0] += right[0]
            blocks[-1][1] += right[1]
    return [total/count for total, count in blocks for _ in range(count)]


def transform(points, model):
    peak = max(range(len(points)), key=lambda i: points[i][1])
    values = [v for _, v in points[peak:]]
    if model == 'raw':
        adjusted = values
    elif model == 'pava_equal_visit':
        adjusted = pava_decreasing(values)
    elif model == 'cumulative_min':
        adjusted = [min(values[:i+1]) for i in range(len(values))]
    elif model == 'reverse_cumulative_max':
        adjusted = [max(values[i:]) for i in range(len(values))]
    else:
        raise ValueError(model)
    return points[:peak] + [(points[peak+i][0], value) for i, value in enumerate(adjusted)]


def threshold_result(points, threshold):
    peak = max(range(len(points)), key=lambda i: points[i][1])
    if points[peak][1] < threshold:
        return ('not_reached', '', '', '')
    if points[-1][1] >= threshold:
        return ('unobserved_through_final', '', '', '')
    found = [(a, b, a+(threshold-x)*(b-a)/(y-x))
             for (a,x),(b,y) in zip(points[peak:], points[peak+1:])
             if x >= threshold > y]
    if not found:
        raise ValueError('Expected post-peak crossing')
    a, b, value = found[-1]
    return ('interpolated', value, a, b)


def average(points, start=15., end=225.):
    if points[0][0] > start or points[-1][0] < end:
        return None
    area = 0.
    for (a,x),(b,y) in zip(points, points[1:]):
        lo, hi = max(a, start), min(b, end)
        if lo < hi:
            v0 = x+(y-x)*(lo-a)/(b-a)
            v1 = x+(y-x)*(hi-a)/(b-a)
            area += (hi-lo)*(v0+v1)/2
    return area/(end-start)


def curves():
    groups = {}
    for name, field, statistic in (
        ('olpasiran_sohn_figure3_pixels.csv', 'pixel_y', 'mean_approximate'),
        ('lepodisiran_etable4_single_dose.csv', 'lp_a_change_pct', 'median'),
        ('zerlasiran_etable2_single_dose.csv', 'percent_change', 'median')):
        for row in read(name):
            key = (row['drug'], row['dose_mg'], row.get('population',''), statistic)
            value = ((float(row[field])-128)*100/451 if field == 'pixel_y' else -float(row[field]))
            groups.setdefault(key, []).append((float(row['time_days']), value))
    return {k:sorted(v) for k,v in groups.items()}


def fmt(value):
    return '' if value is None else round(value, 8)


def deletion_comparisons(groups):
    points = {k[1]:v for k,v in groups.items() if k[0] == 'zerlasiran'}
    eligible = {}
    for dose, values in points.items():
        peak = max(range(len(values)), key=lambda i:values[i][1])
        eligible[dose] = [int(t) for t,_ in values[peak+1:-1]]
    rows = []
    for threshold in (50,80,90):
        base = {d:threshold_result(p,threshold)[1] for d,p in points.items()}
        scenarios = [('nominal',None,None)]
        scenarios += [('single_300',d,None) for d in eligible['300']]
        scenarios += [('single_600',None,d) for d in eligible['600']]
        scenarios += [('matched_visit',d,d) for d in sorted(set(eligible['300']) & set(eligible['600']))]
        scenarios += [('joint_all_pairs',a,b) for a,b in product(eligible['300'],eligible['600'])]
        for family,a,b in scenarios:
            values = {dose:threshold_result([(t,v) for t,v in p if t != omit],threshold)[1]
                      for dose,p,omit in [('300',points['300'],a),('600',points['600'],b)]}
            delta = values['300']-values['600']
            nominal_delta = base['300']-base['600']
            rows.append({'threshold_pct':threshold,'scenario_family':family,
                'removed_300_day':a if a is not None else '',
                'removed_600_day':b if b is not None else '',
                'crossing_300_day':fmt(values['300']), 'crossing_600_day':fmt(values['600']),
                'difference_300_minus_600_days':fmt(delta),
                'reverses_nominal_order':str(delta*nominal_delta < 0).lower(),
                'is_tie':str(abs(delta)<1e-10).lower()})
    return rows


def main():
    groups = curves()
    metrics, fitted_points, thresholds, rises = [], [], [], []
    primary = {(r['drug'],r['dose_mg'],r['population']):r
               for r in read('common_window_auec_day15_225.csv')}
    for key, points in sorted(groups.items()):
        drug,dose,population,statistic = key
        meta = {'drug':drug,'dose_mg':dose,'population':population,'source_statistic':statistic}
        nominal = average(points)
        reference = primary[(drug,dose,population)]
        if nominal is None:
            assert reference['coverage_status'] == 'insufficient_follow_up'
        else:
            assert abs(nominal-float(reference['mean_reduction_day15_225_pct'])) <= .050001
        peak = max(range(len(points)), key=lambda i:points[i][1])
        for (a,x),(b,y) in zip(points[peak:],points[peak+1:]):
            if y > x+1e-10:
                rises.append({**meta,'left_day':a,'right_day':b,
                    'left_reduction_pct':fmt(x),'right_reduction_pct':fmt(y),'rise_pp':fmt(y-x)})
        for model in MODELS:
            fitted = transform(points,model)
            value = average(fitted)
            metrics.append({**meta,'model':model,
                'window_start_day':15,'window_end_day':225,
                'coverage_status':'insufficient_follow_up' if value is None else 'complete_window',
                'time_average_pct':fmt(value),
                'change_from_raw_pp':fmt(None if value is None else value-nominal),
                'max_point_adjustment_pp':fmt(max(abs(x-y) for (_,x),(_,y) in zip(points,fitted))),
                'adjusted_visits':sum(abs(x-y)>1e-10 for (_,x),(_,y) in zip(points,fitted))})
            for (time,raw),(_,adjusted) in zip(points,fitted):
                fitted_points.append({**meta,'model':model,'time_day':time,
                    'raw_reduction_pct':fmt(raw),'transformed_reduction_pct':fmt(adjusted)})
            if statistic == 'median':
                for threshold in (50,80,90):
                    status,cross,left,right = threshold_result(fitted,threshold)
                    thresholds.append({**meta,'model':model,'threshold_pct':threshold,
                        'crossing_status':status,'crossing_day':fmt(cross) if cross != '' else '',
                        'model_bracket_left_day':left,'model_bracket_right_day':right})
    # Separate marginal concentration/relative summaries: sign discordance is not an error test.
    transitions = []
    for dose in ('300','600'):
        source = sorted((r for r in read('zerlasiran_etable2_single_dose.csv') if r['dose_mg']==dose),
                        key=lambda r:float(r['time_days']))
        for a,b in zip(source,source[1:]):
            concentration = float(b['median_lpa_nmoll'])-float(a['median_lpa_nmoll'])
            reduction = float(a['percent_change'])-float(b['percent_change'])
            transitions.append({'dose_mg':dose,'left_day':a['time_days'],'right_day':b['time_days'],
                'left_n':a['n'],'right_n':b['n'],
                'median_concentration_change_nmoll':fmt(concentration),
                'median_reduction_change_pp':fmt(reduction),
                'direction_discordant':str(concentration*reduction>0).lower()})
    outputs = [('recovery_shape_metrics.csv',metrics), ('recovery_shape_points.csv',fitted_points),
        ('median_threshold_shape_sensitivity.csv',thresholds),
        ('zerlasiran_ordering_deletion_scenarios.csv',deletion_comparisons(groups)),
        ('zerlasiran_marginal_summary_transitions.csv',transitions),
        ('post_peak_nonmonotonic_visits.csv',rises)]
    for name, rows in outputs:
        write(name,rows)
        print(name, len(rows), 'derived rows')


if __name__ == '__main__':
    main()
