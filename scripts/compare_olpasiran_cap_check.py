#!/usr/bin/env python3
"""Compare an already locked AI method check; never modify either reading."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def read(path):
    with path.open(newline='') as h:return list(csv.DictReader(h))


def average(rows,field):
    points=sorted((float(r['time_days']),float(r[field])) for r in rows)
    return sum((b-a)*(x+y)/2 for (a,x),(b,y) in zip(points,points[1:]))/210


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('reading_dir',type=Path)
    args=p.parse_args();path=args.reading_dir/'reading.csv'
    metadata=json.loads((args.reading_dir/'locked_reading.json').read_text())
    if hashlib.sha256(path.read_bytes()).hexdigest()!=metadata['reading_sha256']:
        raise SystemExit('Locked reading bytes changed')
    source=ROOT/'data/olpasiran_sohn_figure3_pixels.csv'
    first=read(source);second=read(path)
    key=lambda r:(r['dose_mg'],r['population'],int(r['time_days']))
    old={key(r):r for r in first};assert len(old)==35 and set(map(key,second))==set(old)
    result=[]
    for row in second:
        original=old[key(row)];v1=(float(original['pixel_y'])-128)*100/451
        accepted=row['status']=='approximate_read';v2=float(row['candidate_reduction_pct']) if row['candidate_reduction_pct'] else None
        delta=None if not accepted or v2 is None else v2-v1
        result.append(dict(dose_mg=row['dose_mg'],population=row['population'],time_days=row['time_days'],
            additional_read_status=row['status'],primary_reduction_pct=v1,
            additional_accepted_reduction_pct=v2 if accepted else None,
            unadjudicated_candidate_pct=v2 if not accepted else None,
            signed_difference_pp=delta,absolute_difference_pp=None if delta is None else abs(delta),
            primary_heuristic_tolerance_pp=float(original['digitization_uncertainty_pp']),
            exceeds_primary_tolerance=None if delta is None else abs(delta)>float(original['digitization_uncertainty_pp']),
            note=row['note']))
    groups=[]
    for dose,population in sorted({(r['dose_mg'],r['population']) for r in second},key=lambda k:(int(k[0]),k[1])):
        rows=[r for r in result if (r['dose_mg'],r['population'])==(dose,population)]
        complete=all(r['additional_read_status']=='approximate_read' for r in rows)
        new=average(rows,'additional_accepted_reduction_pct') if complete else None
        baseline=average(rows,'primary_reduction_pct')
        groups.append(dict(dose_mg=dose,population=population,
            accepted_points=sum(r['additional_read_status']=='approximate_read' for r in rows),
            status='complete_separate_curve' if complete else 'incomplete_no_full_window_average',
            primary_average_pct=baseline,separate_average_pct=new,
            difference_pp=None if new is None else new-baseline))
    with (args.reading_dir/'comparison.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(result[0]),lineterminator='\n');w.writeheader();w.writerows(result)
    accepted=[r for r in result if r['absolute_difference_pp'] is not None]
    summary=dict(scope='additional_nonblinded_AI_method_check_not_independent_extraction_or_human_repeatability',
        primary_input_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        locked_reading_sha256=metadata['reading_sha256'],planned_points=35,accepted_points=len(accepted),
        unresolved_points=[{k:r[k] for k in ('dose_mg','population','time_days','additional_read_status','note')}
                           for r in result if r['absolute_difference_pp'] is None],
        maximum_accepted_absolute_difference_pp=max(r['absolute_difference_pp'] for r in accepted),
        accepted_points_exceeding_primary_heuristic_tolerance=sum(r['exceeds_primary_tolerance'] for r in accepted),
        cohort_comparisons=groups,
        interpretation='Agreement is descriptive. Tolerances are not statistical intervals. '
            'Missing/ambiguous points are not imputed and primary inputs are not replaced.')
    (args.reading_dir/'comparison_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
