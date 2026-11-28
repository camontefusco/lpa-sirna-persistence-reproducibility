#!/usr/bin/env python3
"""Deterministic rounding stress, not sampling uncertainty or unrounded data."""
import csv
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    with path.open(newline='', encoding='utf-8') as handle:
        return list(csv.DictReader(handle))


def area(points, start, end):
    total = 0.0
    for (x, y), (xx, yy) in zip(points, points[1:]):
        lo, hi = max(x, start), min(xx, end)
        if hi > lo:
            a = y + (yy-y)*(lo-x)/(xx-x)
            b = y + (yy-y)*(hi-x)/(xx-x)
            total += (hi-lo)*(a+b)/2
    return total/(end-start)


def crossing(points, threshold):
    found = [x+(threshold-y)*(xx-x)/(yy-y)
             for (x,y),(xx,yy) in zip(points, points[1:])
             if y >= threshold > yy]
    return found[-1] if found else None


def calculate():
    source = ROOT/'data/zerlasiran_etable2_single_dose.csv'
    groups = {dose: [] for dose in ('300','600')}
    for row in rows(source):
        groups[row['dose_mg']].append((float(row['time_days']),-float(row['percent_change'])))
    out = {'assumption':'Each whole-percent source median varies independently within a closed +/-0.5 percentage-point interval. Boundary endpoints are conservative stresses, not assertions about tie-breaking.',
           'scope':'Fixed published visit schedule; no sampling, attrition, assay or biological uncertainty quantified.',
           'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
           'windows':[], 'crossings':[], 'near_threshold_cells':[]}
    for p in groups.values(): p.sort()
    for start,end in [(15,225),(7,365),(225,365)]:
        values = {dose:area(p,start,end) for dose,p in groups.items()}
        diff = values['300']-values['600']
        out['windows'].append({'start_day':start,'end_day':end,
            'average_reduction_pct':values,'difference_300_minus_600_pp':diff,
            'rounding_difference_interval_pp':[diff-1,diff+1],
            'ordering_can_reverse_under_rounding':diff-1 <= 0 <= diff+1})
    for dose,p in groups.items():
        for threshold in (50,80,90):
            vals=[]
            for offsets in itertools.product((-.5,.5),repeat=len(p)):
                v=crossing([(x,y+d) for (x,y),d in zip(p,offsets)],threshold)
                assert v is not None
                vals.append(v)
            out['crossings'].append({'dose_mg':dose,'threshold_pct':threshold,
                'nominal_day':crossing(p,threshold),'rounding_corner_range_day':[min(vals),max(vals)],
                'corner_scenarios':len(vals)})
    for name,field in [('lepodisiran_etable4_single_dose.csv','lp_a_change_pct'),
                       ('zerlasiran_etable2_single_dose.csv','percent_change')]:
        for r in rows(ROOT/'data'/name):
            for threshold in (50,80,90):
                if abs(-float(r[field])-threshold) <= .5:
                    out['near_threshold_cells'].append({'drug':r['drug'],'dose_mg':r['dose_mg'],
                        'day':r['time_days'],'threshold_pct':threshold,'reported_reduction_pct':-float(r[field])})
    return out


if __name__ == '__main__':
    path=ROOT/'data/rounding_precision_check.json'
    path.write_text(json.dumps(calculate(),indent=2)+'\n')
    print('Wrote',path)
