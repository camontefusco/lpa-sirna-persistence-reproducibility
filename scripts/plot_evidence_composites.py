#!/usr/bin/env python3
"""Plot descriptive sensitivity and observation coverage; never sampling intervals."""
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRUGS = ('olpasiran', 'lepodisiran', 'zerlasiran')


def read(name):
    with (ROOT/'data'/name).open(newline='', encoding='utf-8') as handle:
        return list(csv.DictReader(handle))


def key(row):
    return row['drug'], row['dose_mg'], row.get('population', '')


def label(k, full=False):
    drug, dose, population = k
    population = {'Japanese': 'J', 'non-Japanese': 'non-J'}.get(population, population)
    return (drug.title()+' ' if full else '')+dose+' mg'+(' '+population if population else '')


def curves():
    groups = defaultdict(list)
    for file, field in [('olpasiran_sohn_figure3_digitized.csv', 'lpa_percent_change_digitized'),
                        ('lepodisiran_etable4_single_dose.csv', 'lp_a_change_pct'),
                        ('zerlasiran_etable2_single_dose.csv', 'percent_change')]:
        for row in read(file):
            groups[key(row)].append((float(row['time_days']), -float(row[field])))
    return {k: sorted(v) for k, v in groups.items()}


def ordered_keys():
    return sorted(curves(), key=lambda k: (DRUGS.index(k[0]), float(k[1]), k[2]))


def save(fig, stem):
    out = ROOT/'outputs/figures'/stem
    for ext in ('pdf', 'svg', 'png'):
        metadata = {'CreationDate': None, 'ModDate': None} if ext == 'pdf' else {'Date': None} if ext == 'svg' else None
        fig.savefig(out.with_suffix('.'+ext), dpi=300, facecolor='white', metadata=metadata)
    path = out.with_suffix('.svg')
    path.write_text('\n'.join(s.rstrip() for s in path.read_text().splitlines())+'\n')
    plt.close(fig)
    print(out)


def sensitivity():
    rows = read('auec_window_sensitivity.csv')
    assert len(rows) == 39
    lookup = {(key(r), int(r['window_end_day'])): r for r in rows}
    fig, axes = plt.subplots(2, 3, figsize=(7.2, 6.5))
    for col, drug in enumerate(DRUGS):
        keys = [k for k in ordered_keys() if k[0] == drug]
        for row in (0, 1):
            ax = axes[row, col]
            ax.set_yticks(range(len(keys)), [label(k) for k in keys])
            ax.set_ylim(len(keys)-.5, -.7)
            ax.grid(axis='x', color='.9', linewidth=.5)
            ax.set_title('abcdef'[row*3+col]+'  '+drug.title()+'\n'+
                         ('Approximate means' if col == 0 else 'Medians'), loc='left', fontsize=9)
        for y, k in enumerate(keys):
            for end, marker, offset in [(225, 'o', -.18), (180, 's', 0), (197, '^', .18)]:
                r = lookup[k, end]
                if r['nominal_time_average_pct']:
                    axes[0, col].plot(float(r['nominal_time_average_pct']), y+offset,
                                      marker, color='black', mfc='white', ms=4)
            r = lookup[k, 225]
            if r['nominal_time_average_pct']:
                nominal = float(r['nominal_time_average_pct'])
                lo, hi = [float(r[f'deletion_{bound}_time_average_pct'])-nominal for bound in ('min', 'max')]
                axes[1, col].plot([lo, hi], [y, y], color='black', lw=1.5)
                axes[1, col].plot(0, y, 'o', color='black', ms=3)
            else:
                axes[0, col].text(3, y-.18, '225: unavailable', fontsize=6.5)
                axes[1, col].text(-4.5, y, 'Follow-up ends day 197', fontsize=6.5)
        axes[0, col].set(xlim=(0, 102), xticks=[0, 25, 50, 75, 100], xlabel='Time-averaged reduction (%)')
        axes[1, col].axvline(0, color='.6', ls=':', lw=.8)
        axes[1, col].set(xlim=(-5, 5), xticks=[-4, -2, 0, 2, 4], xlabel='Visit-deletion change (pp)')
    handles = [Line2D([], [], marker=m, ls='', color='black', mfc='white', label=f'Days 15–{end}')
               for end, m in [(225, 'o'), (180, 's'), (197, '^')]]
    fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(.5, .99), ncol=3, frameon=False, fontsize=8)
    fig.text(.5, .015, 'Bottom row: primary-window perturbation ranges, not confidence intervals. J = Japanese.',
             ha='center', fontsize=7)
    fig.subplots_adjust(left=.145, right=.98, top=.87, bottom=.11, hspace=.65, wspace=.75)
    save(fig, 'window_visit_sensitivity_composite')


def thresholds():
    rows = read('zerlasiran_threshold_sensitivity.csv')
    assert len(rows) == 6
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 6.2))
    groups = curves()
    for i, dose in enumerate(('300', '600')):
        left, right = axes[i]
        points = groups['zerlasiran', dose, '']
        times, values = zip(*points)
        left.plot(times, values, '-o', color='black', mfc='white', ms=4, lw=1)
        for threshold in (50, 80, 90):
            left.axhline(threshold, color='.65', lw=.7, ls=':')
        if dose == '300':
            left.axvline(210, color='.5', ls='--', lw=.8)
            left.text(218, 102, 'n = 5 from day 210', fontsize=7, va='top')
        else:
            left.text(218, 102, 'n = 6 throughout', fontsize=7, va='top')
        left.set(xlim=(0, 375), ylim=(0, 105), xticks=[0, 90, 180, 270, 365],
                 yticks=[0, 50, 80, 90, 100], ylabel='Median reduction (%)', xlabel='Days after one dose')
        left.set_title('ac'[i]+f'  Zerlasiran {dose} mg observations', loc='left', fontsize=9)
        for j, threshold in enumerate(('50', '80', '90')):
            r = next(r for r in rows if r['dose_mg'] == dose and r['threshold_pct'] == threshold)
            right.plot([float(r['last_above_day']), float(r['first_below_day'])], [j, j], color='black', lw=2)
            right.plot(float(r['linear_crossing_day']), j, 'D', color='black', ms=4)
            right.plot([float(r['leave_one_visit_out_min_day']), float(r['leave_one_visit_out_max_day'])],
                       [j+.17, j+.17], color='black', ls=':', lw=1.4)
        right.set(xlim=(60, 365), xticks=[60, 150, 225, 300, 365], ylim=(2.5, -.5),
                  yticks=[0, 1, 2], yticklabels=['50%', '80%', '90%'], xlabel='Crossing day (cohort curve)')
        right.set_title('bd'[i]+'  Observed brackets and sensitivity', loc='left', fontsize=9)
    handles = [Line2D([], [], color='black', lw=2, label='Observed-visit bracket'),
               Line2D([], [], color='black', marker='D', ls='', label='Linear crossing'),
               Line2D([], [], color='black', ls=':', label='Visit-deletion range')]
    fig.legend(handles=handles, loc='lower center', ncol=3, frameon=False, fontsize=7, bbox_to_anchor=(.5, .03))
    fig.text(.5, .012, 'Descriptive cohort summaries. Neither individual durations nor confidence intervals.', ha='center', fontsize=7)
    fig.subplots_adjust(left=.09, right=.98, top=.94, bottom=.15, hspace=.5, wspace=.35)
    save(fig, 'supp_threshold_brackets_composite')


def coverage():
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 6.3), sharey=True)
    groups = curves()
    keys = ordered_keys()
    axes[0].axvspan(15, 225, color='.92', zorder=0)
    for y, k in enumerate(keys):
        points = groups[k]
        t, v = zip(*points)
        axes[0].plot(t, [y]*len(t), '-o', color='black', mfc='white', ms=2.5, lw=.8)
        axes[1].plot([v[-1], max(v)], [y, y], color='.6', lw=1)
        axes[1].plot(max(v), y, 'o', color='black', mfc='white', ms=5)
        axes[1].plot(v[-1], y, 's', color='black', ms=4)
    for ax in axes:
        ax.set_ylim(len(keys)-.5, -.6)
        for y in (4.5, 10.5): ax.axhline(y, color='.8', lw=.7)
        ax.grid(axis='x', color='.9', lw=.5)
    axes[0].set_yticks(range(len(keys)), [label(k, full=True) for k in keys])
    axes[0].set(xlim=(0, 375), xticks=[0, 90, 180, 270, 365], xlabel='Observed visits (day)')
    axes[0].set_title('a  Observation coverage', loc='left', fontsize=10)
    axes[1].set(xlim=(0, 103), xticks=[0, 25, 50, 75, 100], xlabel='Cohort-summary reduction (%)')
    axes[1].set_title('b  Maximum and final response', loc='left', fontsize=10)
    handles = [Line2D([], [], marker='o', color='black', mfc='white', ls='', label='Observed maximum'),
               Line2D([], [], marker='s', color='black', ls='', label='Final observed visit')]
    fig.legend(handles=handles, loc='lower center', bbox_to_anchor=(.6, .06), ncol=2, frameon=False, fontsize=8)
    fig.text(.5, .025, 'Shading: days 15–225. Olpasiran: approximate means; other studies: medians. J = Japanese.', ha='center', fontsize=7)
    fig.subplots_adjust(left=.30, right=.98, top=.92, bottom=.19, wspace=.18)
    save(fig, 'supp_coverage_response_composite')


def main():
    global plt, Line2D
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'svg.hashsalt': 'lpa-evidence-composites-v1'})
    assert len(ordered_keys()) == 13
    sensitivity()
    thresholds()
    coverage()


if __name__ == '__main__':
    main()
