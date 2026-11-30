#!/usr/bin/env python3
"""Field-level original-source audit; no modification of primary inputs."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT=Path(__file__).resolve().parents[1]
CELL=re.compile(r'NA|(-?\d+(?:\.\d+)?)\s*\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)\s*(a)?')


def text(path,page):
    return subprocess.check_output(['pdftotext','-f',str(page),'-l',str(page),'-layout',str(path),'-'],text=True)


def read(name):
    with (ROOT/'data'/name).open(newline='') as h:return list(csv.DictReader(h))


def parse_lepo(content):
    days=[];found={}
    for line in content.splitlines():
        if re.match(r'^\s*(?:Baseline|Day\s+\d+)\s+',line) and len(re.findall(r'Day\s+\d+',line))>=2:
            days=([0] if 'Baseline' in line else [])+[int(v) for v in re.findall(r'Day\s+(\d+)',line)]
        row=re.match(r'^\s*(4|12|32|96|304|608) mg \(n=6\)\s+(.+)$',line)
        if not row:continue
        if not days:raise ValueError('Missing lepodisiran visit header')
        dose,cells=row.groups();tokens=list(CELL.finditer(cells))
        if len(tokens)<len(days):raise ValueError('Incomplete source row')
        if any(t.group(0)!='NA' for t in tokens[len(days):]):raise ValueError('Unlabelled source value')
        for day,token in zip(days,tokens):
            key=(dose,day)
            if key in found:raise ValueError('Duplicate lepodisiran source cell')
            found[key]=None if token.group(0)=='NA' else (float(token[1]),float(token[2]),float(token[3]),bool(token[4]))
    return found


def zerlasiran_cells(content,regimens):
    lines=content.splitlines();found={};baseline=None
    for line in lines:
        triples=[m for m in CELL.finditer(line) if m.group(1) is not None]
        if len(triples)>=len(regimens) and baseline is None:
            baseline={dose:float(t[1]) for dose,t in zip(regimens,triples)}
            break
    for i,line in enumerate(lines):
        match=re.search(r'\bDay\s+(\d+)',line)
        if not match:continue
        if i==0 or i+1>=len(lines) or 'Value' not in lines[i-1] or 'Percent change' not in lines[i+1]:
            raise ValueError('Unexpected source layout')
        values=list(CELL.finditer(lines[i-1]));changes=list(CELL.finditer(lines[i+1]))
        for dose,v,c in zip(regimens,values,changes):
            key=(dose,int(match[1]))
            found[key]=None if v.group(0)=='NA' else dict(level=float(v[1]),change=float(c[1]),
                low=float(c[2]),high=float(c[3]))
    return baseline,found


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sources',type=Path)
    p.add_argument('--out',type=Path,required=True);args=p.parse_args()
    lepo=args.sources/'joi230131supp3_prod_1701196141.30252.pdf'
    zerla=args.sources/'joi240041supp3_prod_1714681228.3283.pdf'
    records=[]
    def check(filename,key,field,stored,source,note=''):
        equal=(float(stored)==float(source)) if isinstance(source,(int,float)) else str(stored)==str(source)
        records.append(dict(file=filename,key=key,field=field,stored_value=stored,source_value=source,
                            status='match' if equal else 'mismatch',note=note))
    l=parse_lepo(text(lepo,10))
    rows=read('lepodisiran_etable4_single_dose.csv')
    observed={(dose,day) for (dose,day),value in l.items() if value is not None}
    assert observed=={(r['dose_mg'],int(r['time_days'])) for r in rows}
    for row in rows:
        key=(row['dose_mg'],int(row['time_days']));source=l[key]
        check('lepodisiran_etable4_single_dose.csv',str(key),'lp_a_change_pct',row['lp_a_change_pct'],source[0])
        check('lepodisiran_etable4_single_dose.csv',str(key),'blq_flag',row['blq_flag'],'yes' if source[3] else 'no')
        check('lepodisiran_etable4_single_dose.csv',str(key),'n_enrolment_label',row['n'],6,
              'Source row label is enrolment, not the visit contributor count')
    counts={('12',169):6,('12',197):4,('32',169):5,('32',197):5,
            ('96',281):6,('96',309):5,('96',337):5}
    # Counts above were visually rechecked against the retained original Figure 3.
    levels=parse_lepo(text(lepo,8));absolute=parse_lepo(text(lepo,9))
    for row in read('lepodisiran_flagged_visit_audit.csv'):
        key=(row['dose_mg'],int(row['day']));source=l[key]
        for field,v in zip(('median_percent_change','percent_change_iqr_low','percent_change_iqr_high'),source[:3]):
            check('lepodisiran_flagged_visit_audit.csv',str(key),field,row[field],v)
        for field,v in zip(('median_concentration_nmoll','concentration_iqr_low','concentration_iqr_high'),levels[key][:3]):
            check('lepodisiran_flagged_visit_audit.csv',str(key),field,row[field],v)
        check('lepodisiran_flagged_visit_audit.csv',str(key),'median_absolute_change_nmoll',row['median_absolute_change_nmoll'],absolute[key][0])
        check('lepodisiran_flagged_visit_audit.csv',str(key),'n_observed_figure3',row['n_observed_figure3'],counts[key],
              'AI-assisted visual source check, not independent human extraction')
    for filename,page,regimens,ns in (
        ('zerlasiran_etable2_single_dose.csv',4,('300','600'),(6,6)),
        ('zerlasiran_etable3_multiple_dose.csv',5,('200 mg Q4W x2','300 mg Q8W x2','450 mg Q8W x2'),(9,8,9))):
        content=text(zerla,page);baseline,source=zerlasiran_cells(content,regimens)
        rows=read(filename);dose_field='dose_mg' if page==4 else 'dose_regimen'
        assert {(r[dose_field],int(r['time_days'])) for r in rows}=={k for k,v in source.items() if v is not None}
        if page==4:
            assert re.search(r'5 participants in the 300 mg dose group, 6 in the 600 mg dose group',content)
        for row in rows:
            key=(row[dose_field],int(row['time_days']));v=source[key]
            for field,expected in [('percent_change',v['change']),('percent_remaining',100+v['change']),
                ('error_low',v['low']),('error_high',v['high']),('baseline_median_nmoll',baseline[key[0]]),('page',page)]:
                check(filename,str(key),field,row[field],expected)
            expected_n=5 if page==4 and key[0]=='300' and key[1]>150 else ns[regimens.index(key[0])]
            check(filename,str(key),'n',row['n'],expected_n,
                  'Extended single-dose contributor footnote' if page==4 else 'Repeat-dose source group label; not independently verified visit denominator')
            if 'median_lpa_nmoll' in row:check(filename,str(key),'median_lpa_nmoll',row['median_lpa_nmoll'],v['level'])
    args.out.mkdir(parents=True,exist_ok=True)
    with (args.out/'source_field_comparisons.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(records[0]),lineterminator='\n');w.writeheader();w.writerows(records)
    report=dict(scope='AI-assisted_original-source_field_audit_not_independent_human_verification',
        files_sha256={path.name:hashlib.sha256(path.read_bytes()).hexdigest() for path in (lepo,zerla)},
        visual_count_source={'filename':'joi230131f3_1701196141.55522.png',
            'sha256':hashlib.sha256((args.sources/'joi230131f3_1701196141.55522.png').read_bytes()).hexdigest(),
            'method':'Seven specified contributor counts visually checked by AI against original Figure 3'},
        source_observed_lepodisiran_cells=len(observed),lepo_explicit_NA_cells=sum(v is None for v in l.values()),
        comparison_fields=len(records),mismatches=[r for r in records if r['status']=='mismatch'],
        legacy_metadata_notes=['Lepodisiran source_page=20 is a historical source-location label; use current PDF page 10/eTable 4',
                               'Lepodisiran n=6 is enrolment, not visit-specific contribution'],
        not_checked=['every IQR in lepodisiran eTable 4: only seven stored IQR audit rows exist',
                     'individual participant data','all contextual publications','independent human source verification'])
    (args.out/'source_field_audit.json').write_text(json.dumps(report,indent=2)+'\n')
    with (args.out/'source_location_clarifications.csv').open('w',newline='') as h:
        w=csv.writer(h,lineterminator='\n')
        w.writerow(['file','legacy_field','legacy_value','validated_current_pdf_page','source_table','resolution'])
        w.writerow(['lepodisiran_etable4_single_dose.csv','source_page','20','10','eTable 4',
                    'Historical locator retained in frozen inputs; use current PDF page 10 from sources_manifest.csv'])
    print('Checked',len(records),'stored fields; mismatches',len(report['mismatches']))
    if report['mismatches']:raise SystemExit('Source discrepancies require review')


if __name__=='__main__':main()
