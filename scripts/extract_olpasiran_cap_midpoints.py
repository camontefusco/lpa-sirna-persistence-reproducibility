#!/usr/bin/env python3
"""Additional AI-assisted figure check using full-column colour spans.

Reads the supplied large image only, never prior point coordinates. Source
axes/visit anchors are manually calibrated from this image. Prior exposure to
the figure is acknowledged; this is not blinded or independent human reading.
Outputs are append-only by directory: an existing extraction is not replaced.
"""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

DAYS = (15,29,57,85,113,155,225)
DAY_X = (330,414,580,744,909,1157,1569)
ZERO_Y, MINUS100_Y = 213.,965.
COLOURS = (('3','Japanese',2/3),('9','Japanese',0.),
           ('75','Japanese',.44),('75','non-Japanese',.78),('225','Japanese',.083))


def components(rows, gap=4):
    result=[]
    for y in rows:
        if not result or y-result[-1][-1]>gap:
            result.append([int(y)])
        else:
            result[-1].append(int(y))
    return result


def extract(image_path):
    im=Image.open(image_path).convert('RGB')
    if im.size != (1667,1398):
        raise ValueError('Expected the original 1667 x 1398 large source JPEG')
    hsv=np.asarray(im.convert('HSV'),dtype=float)/255
    records=[]
    for dose,population,hue in COLOURS:
        distance=np.abs(hsv[:,:,0]-hue)
        distance=np.minimum(distance,1-distance)
        mask=(distance<=.035)&(hsv[:,:,1]>=.12)&(hsv[:,:,2]<=.98)
        for day,x in zip(DAYS,DAY_X):
            # Full plotting height, not a window seeded by an old y-coordinate.
            evidence=np.flatnonzero(mask[70:1101,x-2:x+3].any(axis=1))+70
            parts=components(evidence)
            component=max(parts,key=lambda p:(len(p),p[-1]-p[0]),default=[])
            upper,lower=(component[0],component[-1]) if component else (None,None)
            midpoint=None if upper is None else (upper+lower)/2
            overlap=dose=='75' and day==57
            insufficient=len(component)<3
            status='ambiguous_overlap' if overlap else 'insufficient_colour' if insufficient else 'approximate_read'
            records.append(dict(dose_mg=dose,population=population,time_days=day,
                x_anchor=x,upper_colour_y=upper,lower_colour_y=lower,
                colour_rows_in_component=len(component),candidate_y=midpoint,
                candidate_reduction_pct=None if midpoint is None else (midpoint-ZERO_Y)*100/(MINUS100_Y-ZERO_Y),
                status=status,
                note='Shared day-57 marker region; no separate centre claimed' if overlap else
                     'Too little colour support; not quantitatively compared' if insufficient else
                     'Full-column colour-span midpoint; candidate approximate centre, not exact source value'))
    return records


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    if (args.out/'locked_reading.json').exists() or (args.out/'reading.csv').exists():
        raise SystemExit('Existing extraction preserved; choose a new version directory')
    records=extract(args.image)
    args.out.mkdir(parents=True,exist_ok=True)
    path=args.out/'reading.csv'
    with path.open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(records[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(records)
    meta=dict(scope='additional_AI_assisted_nonblinded_method_check_not_human_repeatability',
        prior_exposure_to_figure=True,prior_coordinates_loaded_by_extractor=False,
        source_image_sha256=hashlib.sha256(args.image.read_bytes()).hexdigest(),
        image_dimensions=[1667,1398],zero_y=ZERO_Y,minus100_y=MINUS100_Y,
        day_x=dict(zip(map(str,DAYS),DAY_X)),hue_half_width=.035,
        saturation_min=.12,value_max=.98,central_column_half_width_pixels=2,
        row_component_max_gap_pixels=4,
        software={'numpy':np.__version__,'Pillow':Image.__version__},
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        recorded_at_utc=datetime.now(timezone.utc).isoformat(),
        reading_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        unresolved_rule='Both day-57 75-mg points are ambiguous irrespective of candidate centre',
        limitations=['colour span can include error bars or connecting lines',
                     'axis calibration is approximate','no independent human reading',
                     'agreement cannot remove shared extraction errors'])
    (args.out/'locked_reading.json').write_text(json.dumps(meta,indent=2)+'\n')
    print('Locked',path,'SHA256',meta['reading_sha256'])
    print('Approximate reads',sum(r['status']=='approximate_read' for r in records),
          'ambiguous',sum(r['status']=='ambiguous_overlap' for r in records),
          'insufficient',sum(r['status']=='insufficient_colour' for r in records))


if __name__=='__main__':main()
