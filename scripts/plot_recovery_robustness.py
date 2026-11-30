#!/usr/bin/env python3
"""Exploratory recovery figure; transformations and deletions are not observations."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/figures'


def read(name):
    with (ROOT/'data'/name).open(newline='',encoding='utf-8') as handle:
        return list(csv.DictReader(handle))


def main():
    plt.rcParams.update({'pdf.fonttype':42,'svg.hashsalt':'recovery-robustness-v1',
                         'font.size':9})
    fig,axes=plt.subplots(2,2,figsize=(7.1,6.8))
    models=['raw','pava_equal_visit','cumulative_min','reverse_cumulative_max']
    labels=['Stored median','Equal-visit monotonic fit','Cumulative minimum','Reverse cumulative maximum']
    styles=['-','--',':','-.']
    points=read('recovery_shape_points.csv')
    for ax,dose,letter in zip(axes[0],['300','600'],['a','b']):
        for model,label,style in zip(models,labels,styles):
            rows=[r for r in points if r['drug']=='zerlasiran' and r['dose_mg']==dose
                  and r['model']==model and float(r['time_day'])>=60]
            ax.plot([float(r['time_day']) for r in rows],
                    [float(r['transformed_reduction_pct']) for r in rows],
                    color='black' if model=='raw' else '.4',ls=style,
                    marker='o' if model=='raw' else None,ms=3,
                    mfc='white',lw=1.1,label=label)
        ax.axhline(50,color='.7',ls=':',lw=.7)
        ax.set(title=f'{letter}  Zerlasiran {dose} mg recovery',
               xlabel='Days after dose',ylabel='Cohort-median reduction (%)',ylim=(20,102))
    thresholds=read('median_threshold_shape_sensitivity.csv')
    ax=axes[1,0]
    for dose,marker,offset in [('300','o',-.1),('600','s',.1)]:
        vals=[float(next(r['crossing_day'] for r in thresholds if r['drug']=='zerlasiran'
              and r['dose_mg']==dose and r['model']==model and r['threshold_pct']=='50')) for model in models]
        ax.plot([i+offset for i in range(4)],vals,marker=marker,ls='none',
                color='black',mfc='white',label=f'{dose} mg')
    ax.set(title='c  50% crossing under shape assumptions',ylabel='Interpolated crossing day',
           xticks=range(4),xticklabels=['Raw','Monotonic\nfit','Cumulative\nminimum','Reverse\nmaximum'])
    ax.legend(frameon=False)
    ax=axes[1,1]
    scenarios=read('zerlasiran_ordering_deletion_scenarios.csv')
    families=['single_300','single_600','matched_visit','joint_all_pairs']
    for i,family in enumerate(families):
        rows=[r for r in scenarios if r['threshold_pct']=='50' and r['scenario_family']==family]
        for j,r in enumerate(rows):
            ax.plot(i+(j-(len(rows)-1)/2)*(.36/max(1,len(rows)-1)),
                    float(r['difference_300_minus_600_days']),
                    marker='x' if r['reverses_nominal_order']=='true' else 'o',
                    color='black',mfc='white',ms=4,ls='none')
    nominal=next(float(r['difference_300_minus_600_days']) for r in scenarios
                 if r['threshold_pct']=='50' and r['scenario_family']=='nominal')
    ax.axhline(0,color='.4',lw=.8)
    ax.axhline(nominal,color='.6',ls='--',lw=.8)
    ax.set(title='d  50% ordering under visit deletion',ylabel='300 mg minus 600 mg crossing (days)',
           xticks=range(4),xticklabels=['300 mg\nonly','600 mg\nonly','Same visit\nboth','All joint\npairs'])
    for ax in axes.flat:
        ax.spines[['top','right']].set_visible(False)
        ax.tick_params(labelsize=8)
    handles,legend=axes[0,0].get_legend_handles_labels()
    fig.legend(handles,legend,loc='lower center',bbox_to_anchor=(.5,.025),ncol=2,frameon=False,fontsize=8)
    fig.text(.5,.01,'Post-hoc algorithmic sensitivity; no confidence intervals or individual durations',ha='center',fontsize=8)
    fig.subplots_adjust(left=.10,right=.98,bottom=.19,top=.95,hspace=.45,wspace=.38)
    for ext in ('png','pdf','svg'):
        metadata={'CreationDate':None,'ModDate':None} if ext=='pdf' else {'Date':None} if ext=='svg' else None
        fig.savefig(OUT/f'recovery_robustness_composite.{ext}',dpi=300,metadata=metadata)
    plt.close(fig)


if __name__=='__main__':
    main()
