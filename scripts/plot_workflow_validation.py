#!/usr/bin/env python3
"""Plot synthetic validation only; no clinical data or fitted response models."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from validate_workflow_simulation import curves,response,sample,schedules
from explore_recovery_robustness import threshold_result

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/validation/simulation'


def main():
    report=json.loads((OUT/'synthetic_validation_report.json').read_text())
    fig,axes=plt.subplots(2,2,figsize=(8.2,6.8),layout='constrained')
    for ax in axes.flat:
        ax.spines[['top','right']].set_visible(False)
        ax.tick_params(labelsize=8)
    for ax,name,schedule,threshold,label in (
        (axes[0,0],'plateau_then_recovery','source_like_irregular',90,'A  A bracket can contain an inaccurate estimate'),
        (axes[0,1],'brief_dip','monthly',50,'B  Sparse visits can miss a brief dip')):
        segments=curves()[name]
        times=[i*.25 for i in range(1461)]
        points=sample(segments,schedules()[schedule],'complete','exact')
        ax.plot(times,[response(segments,t) for t in times],color='black',lw=1.5,label='Known synthetic curve')
        ax.plot(*zip(*points),'o--',color='#367a9b',ms=3,lw=1,label='Sampled values and linear joins')
        ax.axhline(threshold,color='#a65f35',lw=1,ls=':',label=f'{threshold}% threshold')
        ax.set(xlabel='Day',ylabel='Synthetic reduction (%)',ylim=(0,105),title=label)
        ax.title.set_fontsize(9)
        if name=='plateau_then_recovery':
            estimate=threshold_result(points,threshold)[1]
            ax.plot(estimate,threshold,'x',color='#a65f35',ms=7)
            ax.annotate(f'Interpolated day {estimate:.1f}',(estimate,threshold),xytext=(110,45),
                        fontsize=8,arrowprops={'arrowstyle':'->','lw':.7})
        ax.legend(fontsize=6.7,loc='lower left')
    labels=['Weekly','30-day','60-day','Irregular']
    keys=list(schedules())
    for ax,field,title,ylabel in (
        (axes[1,0],'maximum_absolute_crossing_error_days','C  Maximum crossing error','Absolute error (days)'),
        (axes[1,1],'maximum_absolute_average_error_pp','D  Maximum time-average error','Absolute error (percentage points)')):
        for offset,precision,color in ((-.18,'exact','#367a9b'),(.18,'integer_rounded','#a65f35')):
            values=[next(r[field] for r in report['summaries'] if r['schedule']==key and r['precision']==precision) for key in keys]
            ax.bar([i+offset for i in range(4)],values,width=.34,color=color,
                   label='Exact' if precision=='exact' else 'Integer rounded')
        ax.set_xticks(range(4),labels,fontsize=8)
        ax.set(ylabel=ylabel,title=title)
        ax.title.set_fontsize(9)
        ax.legend(fontsize=7)
    fig.suptitle('Controlled synthetic validation, not clinical observations',fontsize=12)
    for suffix in ('png','pdf','svg'):
        metadata={'CreationDate':None,'ModDate':None} if suffix=='pdf' else {'Date':None} if suffix=='svg' else None
        fig.savefig(OUT/f'synthetic_validation.{suffix}',dpi=300,metadata=metadata)
    plt.close(fig)


if __name__=='__main__':main()
