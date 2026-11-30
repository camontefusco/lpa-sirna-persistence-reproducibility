#!/usr/bin/env python3
"""Render original plotting code to separate 400-dpi RGB submission exports.

Does not resize existing raster images or overwrite reviewed original figures.
"""
import io
import json
import runpy
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
from matplotlib.figure import Figure
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/figures/frontiers_submission'


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    original=Figure.savefig
    def export(fig, filename, *args, **kwargs):
        path=Path(filename);target=OUT/path.name
        if path.suffix=='.png':
            kwargs['dpi']=400
            buffer=io.BytesIO()
            original(fig,buffer,*args,format='png',**kwargs)
            with Image.open(buffer) as im:
                im.convert('RGB').save(target,dpi=(400,400))
        else:original(fig,target,*args,**kwargs)
    Figure.savefig=export
    try:
        for name in ('plot_single_dose_pd.py','plot_decision_tree.py',
                     'plot_evidence_composites.py','plot_recovery_robustness.py'):
            # These scripts normalise their original SVG files after saving.
            # Preserve originals by checking that post-save normalisation is inert.
            before={p:p.read_bytes() for p in (ROOT/'outputs/figures').glob('*.svg')}
            runpy.run_path(str(ROOT/'scripts'/name),run_name='__main__')
            assert all(p.read_bytes()==b for p,b in before.items()),'Original SVG changed'
    finally:Figure.savefig=original
    report=[]
    for p in sorted(OUT.glob('*.png')):
        with Image.open(p) as im:
            effective=im.width/(180/25.4)
            assert im.mode=='RGB' and effective>=300
            report.append({'file':p.name,'width_px':im.width,'height_px':im.height,
                           'mode':im.mode,'dpi_at_180_mm':round(effective,1)})
    (OUT/'export_checks.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
