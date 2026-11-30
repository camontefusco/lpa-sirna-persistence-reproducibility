#!/usr/bin/env python3
"""Source-guided revision of the exploratory colour-span method.

Bridges <=40-pixel colour interruptions, preserving v1 rather than replacing it.
This revision follows source/profile inspection, not a comparison to primary
point values. It is neither blinded nor a validation of the heuristic tolerance.
"""
import argparse
import csv
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import numpy as np
from PIL import Image
from extract_olpasiran_cap_midpoints import DAYS,DAY_X,COLOURS,ZERO_Y,MINUS100_Y,components


def extract(image_path):
    image=Image.open(image_path).convert('RGB')
    if image.size!=(1667,1398):raise ValueError('Unexpected source-image dimensions')
    hsv=np.asarray(image.convert('HSV'),dtype=float)/255
    result=[]
    for dose,population,hue in COLOURS:
        distance=np.abs(hsv[:,:,0]-hue);distance=np.minimum(distance,1-distance)
        mask=(distance<=.035)&(hsv[:,:,1]>=.12)&(hsv[:,:,2]<=.98)
        for day,x in zip(DAYS,DAY_X):
            rows=np.flatnonzero(mask[70:1101,x-2:x+3].any(axis=1))+70
            groups=components(rows,gap=40)
            part=max(groups,key=lambda p:(len(p),p[-1]-p[0]),default=[])
            midpoint=(part[0]+part[-1])/2 if part else None
            if dose=='75' and day==57:
                status,note='ambiguous_overlap','Two 75-mg markers overlap; candidate is not a separately resolved mean'
            elif dose=='225' and day==15:
                status,note='ambiguous_occlusion','Early high-dose marker/error-bar overlap; colour span does not resolve both endpoints'
            elif len(part)<3:
                status,note='insufficient_colour','Colour evidence too sparse; candidate is not an accepted reading'
            else:
                status,note='approximate_read','Exploratory interrupted colour-span midpoint; not an exact tabulated observation'
            result.append(dict(dose_mg=dose,population=population,time_days=day,x_anchor=x,
                upper_colour_y=part[0] if part else None,lower_colour_y=part[-1] if part else None,
                colour_rows_in_component=len(part),candidate_y=midpoint,
                candidate_reduction_pct=None if midpoint is None else (midpoint-ZERO_Y)*100/(MINUS100_Y-ZERO_Y),
                status=status,note=note))
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image',type=Path);parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    if (args.out/'reading.csv').exists() or (args.out/'locked_reading.json').exists():
        raise SystemExit('Existing extraction preserved; use a new version directory')
    records=extract(args.image);args.out.mkdir(parents=True,exist_ok=True)
    path=args.out/'reading.csv'
    with path.open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(records[0]),lineterminator='\n');w.writeheader();w.writerows(records)
    meta=dict(scope='additional_AI_assisted_nonblinded_method_check_not_human_repeatability',
        method='source-guided_v2_interrupted_colour_span',prior_attempt='v1 preserved unchanged',
        prior_exposure_to_figure=True,prior_coordinates_loaded_by_extractor=False,
        revision_basis='Source image and v1 colour profiles; no stored-coordinate comparison before lock',
        source_image_sha256=hashlib.sha256(args.image.read_bytes()).hexdigest(),
        zero_y=ZERO_Y,minus100_y=MINUS100_Y,day_x=dict(zip(map(str,DAYS),DAY_X)),
        row_component_max_gap_pixels=40,hue_half_width=.035,saturation_min=.12,value_max=.98,
        software={'numpy':np.__version__,'Pillow':Image.__version__},
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        constants_script_sha256=hashlib.sha256((Path(__file__).parent/'extract_olpasiran_cap_midpoints.py').read_bytes()).hexdigest(),
        recorded_at_utc=datetime.now(timezone.utc).isoformat(),
        reading_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        limitations=['source-guided exploratory revision','not independent human extraction',
                    'colour extent can be incomplete or contaminated','axis calibration approximate',
                    'unresolved candidates must not be used to fill a complete response curve'])
    (args.out/'locked_reading.json').write_text(json.dumps(meta,indent=2)+'\n')
    print('Locked',path,'SHA256',meta['reading_sha256'])
    print({status:sum(r['status']==status for r in records) for status in sorted({r['status'] for r in records})})


if __name__=='__main__':main()
