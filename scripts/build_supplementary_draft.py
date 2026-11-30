#!/usr/bin/env python3
"""Render a supplementary Markdown draft from existing analysis outputs."""
import argparse
import csv
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from plot_evidence_composites import curves, ordered_keys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs/manuscript/ejcp_supplementary_draft.md'


def read(name):
    with (ROOT/'data'/name).open(newline='', encoding='utf-8') as h:
        return list(csv.DictReader(h))


def fmt(value, digits=1):
    return f'{float(value):.{digits}f}' if value not in ('',None) else 'Not estimable'


def day(value):
    return str(Decimal(value).quantize(Decimal('1'), rounding=ROUND_HALF_UP))


def cohort(r):
    return r['drug'].title() + ' ' + r['dose_mg'] + ' mg' + (
        ', ' + r['population'] if r.get('population') else '')


def table(headers, rows):
    def line(cells):
        return '| ' + ' | '.join(str(v).replace('|', '\\|') for v in cells) + ' |'
    return '\n'.join([line(headers), line(['---']*len(headers))] + [line(r) for r in rows])


def build():
    reevaluation = json.loads((ROOT/'data/recovery_reevaluation.json').read_text())
    primary = read('common_window_auec_day15_225.csv')
    crossings = read('zerlasiran_threshold_sensitivity.csv')
    sensitivity = read('auec_window_sensitivity.csv')
    assert len(primary) == 13 and len(crossings) == 6 and len(sensitivity) == 39
    assert sum(r['coverage_status'] == 'complete_window' for r in primary) == 12
    assert len(read('auec_visit_deletion_scenarios.csv')) == 259
    curve_data = curves()
    statuses = read('pd_censoring_summary.csv')
    assert len(statuses) == 39
    status_labels = {
        'below_at_final_crossing_not_estimated': 'Below at final; crossing not estimated',
        'crossing_at_observed_visit': 'Crossing at an observed visit',
        'descending_crossing_interpolated': 'Downward crossing interpolated',
        'not_reached_in_observed_visits': 'Not reached at observed visits',
        'right_censored_at_final_visit': 'At or above at final; crossing unobserved',
        'right_censored_with_reading_tolerance': 'At or above at final, including reading tolerance',
        'uncertain_at_final_with_reading_tolerance': 'Final status uncertain within reading tolerance'}
    sections = [
        '# Online Resource 1 Supplementary methods and results',
        'Article: Clinical pharmacodynamic persistence after single-dose LPA-targeting '
        'GalNAc-siRNA: a source-audited descriptive benchmark',
        'Journal: European Journal of Clinical Pharmacology',
        'Author and corresponding author: Carlos Montefusco; cmontefusco@gmail.com; '
        'ORCID 0000-0003-4167-4653',
        '1. Independent Researcher in Data Science and AI for Pharmaceutical Industry; '
        'Berlin, Germany.',
        '2. Member of Brazil-Africa Group for Scientific Research and Writing (GPEC), '
        'Portuguese-Speaking African Countries (PALOPs); Federal University of Ceará (UFC), '
        'Fortaleza, Brazil.',
        'This author-review draft accompanies the descriptive aggregate-data analysis of '
        'olpasiran, lepodisiran and zerlasiran. It is not an independently verified source '
        'dataset, a public release, or a finalized journal submission. No download URL '
        'or permanent archive identifier has been assigned.',
        '## Supplementary methods',
        'Reduction is the negative of percentage change from baseline. Source means '
        'and medians are retained separately. Area under the cohort-summary reduction '
        'curve (AUEC) is calculated by trapezoidal integration with linear interpolation '
        'only between observed visits, never extrapolation. Dividing by window length '
        'gives time-averaged reduction. The area under a median curve is not a median '
        'participant-level area. The primary day 15–225 window contains 210 days.',
        'The day 15–180 and day 15–197 checks were added retrospectively. For each eligible '
        'window, the area diagnostic removes one visit strictly inside the window at a '
        'time, retaining every visit at or outside its boundaries; peak visits can be '
        'removed and interpolated boundary values can change. This differs from the '
        'zerlasiran threshold diagnostic, which retains the peak and final visit and '
        'deletes each eligible interior post-peak visit. Table S3 reports the last '
        'downward crossing after a peak, not a continuous or participant-level duration.',
        'The deletion ranges are perturbation diagnostics, not confidence intervals. '
        'Small cohorts, changing late-visit contributors, assay below-quantification '
        '(BLQ) flags and mean/median differences are not resolved by these checks. '
        'Zerlasiran 300 mg has six contributors through day 150 and five from day 210; '
        '600 mg has six throughout. Lepodisiran 304/608 mg have 6/11 BLQ-marked visit '
        'medians. No pooled inference, placebo-adjusted area, dose-normalized ranking '
        'or intracellular residence estimate is reported.',
        'Lepodisiran follow-up could stop according to individual response [Nissen 2023]. '
        'Six enrolled participants per dose do not establish six contributors at each visit. '
        'The primary article reports fewer than three contributors as its late suppression '
        'cutoff in Methods and fewer than four in the Figure 3 caption. This discrepancy is '
        'unresolved. Its Lp(a) assay LLOQ was 6.6 nmol/L and BLQ concentrations were imputed '
        'as LLOQ/2; published summaries are retained without participant-level re-imputation. '
        'Late medians may describe a response-selected subset. This is a limitation, not '
        'a demonstrated explanation for a particular rise.',
        '## Table S1 Source selection',
        table(['Study', 'Trial', 'Quantitative source', 'Role'], [
            ['Sohn 2022 olpasiran', 'NCT04987320', 'Figure 3 approximate means; days 15–225', 'Five quantitative cohorts'],
            ['Nissen 2023 lepodisiran', 'NCT04914546', 'Supplement 3 eTable 4 medians', 'Six quantitative cohorts; 4 mg lacks day 225'],
            ['Nissen 2024 zerlasiran', 'NCT04606602', 'Supplement 3 eTable 2 medians', 'Two extended single-dose cohorts'],
            ['Koren 2022 olpasiran', 'NCT03626662', 'No usable visit series extracted from available material', 'Context only; no longitudinal metrics']]),
        'Exact publication identities and source-file hashes are in `sources_manifest.csv`. '
        'This is a selected-source set, not a systematic or exhaustive review.',
        '## Table S2 Primary common-window area and time average',
        table(['Cohort','Source statistic','AUEC day 15–225 (%-days)','Time average (%)'], [
            [cohort(r), r['summary_statistic'], fmt(r['auec_day15_225_percent_days']),
             fmt(r['mean_reduction_day15_225_pct'])] for r in primary]),
        'Source: `data/common_window_auec_day15_225.csv`. All 13 rows are retained; '
        '12 areas are estimable. Olpasiran values are approximate figure readings. '
        'Heuristic figure-reading tolerance is not a clinical confidence interval.',
        '## Table S3 Zerlasiran observed crossing brackets and visit sensitivity',
        table(['Dose (mg)','Threshold (%)','Observed bracket (day; reduction)','Linear crossing (day)',
               'Deletion range (day)'], [
            [r['dose_mg'], r['threshold_pct'],
             f"{r['last_above_day']}; {fmt(r['last_above_reduction_pct'],0)}% → "
             f"{r['first_below_day']}; {fmt(r['first_below_reduction_pct'],0)}%",
             day(r['linear_crossing_day']),
             day(r['leave_one_visit_out_min_day'])+'–'+day(r['leave_one_visit_out_max_day'])]
            for r in crossings]),
        'Source: `data/zerlasiran_threshold_sensitivity.csv`. Each nominal bracket spans '
        '30–60 days. Derived days are rounded to whole days without implying one-day '
        'measurement precision; unrounded values remain in the CSV. Five deletion '
        'scenarios are evaluated per dose/threshold. Overlapping ranges do not establish '
        'equivalence or a significance test.',
        '## Table S4 Window and area visit-deletion sensitivity',
        table(['Cohort','Window (day)','Nominal average (%)','Deletion range (%)','Largest absolute change (pp)'], [
            [cohort(r),r['window_start_day']+'–'+r['window_end_day'],
             fmt(r['nominal_time_average_pct']),
             (fmt(r['deletion_min_time_average_pct'])+'–'+fmt(r['deletion_max_time_average_pct'])
              if r['deletion_min_time_average_pct'] else 'Not estimable'),
             fmt(r['max_absolute_difference_pp'])] for r in sensitivity]),
        'Source: `data/auec_window_sensitivity.csv`: 39 cohort/window rows, 38 estimable. '
        'The complete 259 individual deletion scenarios are in '
        '`data/auec_visit_deletion_scenarios.csv`. Ranges include perturbed curves only; '
        'the nominal value need not lie inside. Different windows describe different '
        'calendar periods, not interchangeable estimates of one fixed estimand.',
        '## Table S5 Complete cohort response and follow-up summary',
        table(['Cohort', 'Statistic', 'Observed maximum (%)', 'Final visit (day)', 'Final reduction (%)'], [
            [cohort({'drug': k[0], 'dose_mg': k[1], 'population': k[2]}),
             'Approximate mean' if k[0] == 'olpasiran' else 'Median',
             fmt(str(max(v for _, v in curve_data[k]))),
             day(str(curve_data[k][-1][0])), fmt(str(curve_data[k][-1][1]))]
            for k in ordered_keys()]),
        'Sources: the three visit-level input CSVs used in Figure 1. All 13 cohorts are '
        'shown, including lepodisiran 4 mg. Maxima are observed cohort-summary maxima, '
        'not fitted Emax parameters. Final responses occur at different days and are '
        'not matched-time comparisons. Olpasiran observations begin at day 15; earlier '
        'visits were not reconstructed. BLQ and contributor-count limitations apply.',
        '## Table S6 Complete threshold-status inventory',
        table(['Cohort', 'Threshold (%)', 'Last observed at or above (day)',
               'Estimated crossing (day)', 'Final visit (day)', 'Status'], [
            [cohort(r), r['threshold_pct'],
             day(r['last_observed_at_or_above_day']) if r['last_observed_at_or_above_day'] else 'None observed',
             day(r['estimated_descending_crossing_day']) if r['estimated_descending_crossing_day'] else 'Not estimated',
             day(r['final_visit_day']), status_labels[r['status']]] for r in statuses]),
        'Source: `data/pd_censoring_summary.csv`. All 39 cohort/threshold combinations '
        'are retained. The last visit at or above a threshold is not the duration of '
        'continuous suppression and is not necessarily the left endpoint of the final '
        'descending-crossing bracket. Unobserved crossings are not imputed. The '
        'zerlasiran interpolation and deletion diagnostics are detailed in Table S3. '
        'Reading tolerance is a heuristic extraction sensitivity, not a sampling interval.',
        '## Table S7 Exploratory shape sensitivity for zerlasiran',
        'These post-hoc diagnostics retain the first observed maximum and all earlier visits. '
        'After that maximum, decreasing isotonic least-squares regression uses equal weight per visit; '
        'the running minimum and reverse running maximum provide two further deterministic shape stresses. '
        'They are assumptions, not corrected observations, confidence intervals or biological bounds. '
        'Shared-window averages retain the day 15–225 integration rule without extrapolation.',
        table(['Dose (mg)', 'Shape assumption', '50% crossing (day)', 'Day 15–225 average (%)'], [
            [r['dose_mg'], {'raw':'Stored curve','pava_equal_visit':'Equal-visit decreasing fit',
                           'cumulative_min':'Running minimum','reverse_cumulative_max':'Reverse running maximum'}[r['model']],
             fmt(r['crossing_day'],2),
             fmt(next(v['time_average_pct'] for v in read('recovery_shape_metrics.csv')
                      if v['drug'] == r['drug'] and v['dose_mg'] == r['dose_mg'] and v['model'] == r['model']),2)]
            for r in read('median_threshold_shape_sensitivity.csv')
            if r['drug'] == 'zerlasiran' and r['threshold_pct'] == '50']),
        'The later 300-mg 50% crossing persists under all three transformations, whereas '
        '600 mg retains the higher shared-window average. These metrics describe different aspects '
        'of cohort responses and do not establish an inverse biological dose response. '
        'Deleting a visit from only 300 mg (five scenarios), only 600 mg (five), or the same '
        'visit from both (five) never reverses the nominal 50% ordering. Of 25 joint pairs, '
        'one reverses it: deleting day 270 from 300 mg and day 210 from 600 mg yields '
        '217.50 and 256.29 days. The matched-visit scenarios are included in the joint pairs; '
        'scenario counts are not independent samples or probabilities. No reversals occur '
        'at 80% or 90%. Overlapping marginal ranges alone do not establish a reversal.',
        'Eleven stored post-peak upward transitions are flagged, including lepodisiran 96 mg '
        'rising from 59% to 74% at days 281–309. Three zerlasiran transitions have opposite '
        'directions in median absolute concentration and median percentage reduction: 300 mg '
        'days 210–270 and 600 mg days 210–270 and 270–330. Contributor counts are unchanged '
        'within each pair. Separate marginal medians need not be algebraically equivalent; '
        'original-source reinspection confirmed these cells without changing the inputs. '
        'Shape transformations cannot recover participant variability, attrition effects or BLQ values.',
        'The six CSVs and methods are indexed in `recovery_robustness_2026-10-21.md`. '
        'All primary numerical results remain unchanged; these checks use stored inputs, '
        'with subsequent checks against the recovered original supplements, not an independent olpasiran reading.',
        'Original lepodisiran Figure 3 confirms observation counts of 6 to 4 for the 12-mg '
        'rise at days 169–197, 5 to 5 for the 32-mg rise at days 169–197, and 6 to 5 for '
        'the 96-mg rise at days 281–309. The 96-mg fall from 74% to 58% at days 309–337 '
        'has five observations at both visits. These seven percentage cells have no BLQ '
        'footnote in eTable 4. Count changes cannot explain every transition; equal counts '
        'do not prove identical contributors. Selection or rank changes are plausible, not established causes. '
        'Verified counts, medians and IQRs are retained in data/lepodisiran_flagged_visit_audit.csv.',
        'The recovered supplements match the historical SHA-256 manifest. The combined '
        'source-table check passed for 107 lepodisiran medians/BLQ flags and 20 zerlasiran '
        'visit-dose rows. Relevant pages and the original lepodisiran Figure 3 count rows '
        'were visually inspected. This was AI-assisted source verification, not independent human extraction. '
        'Zerlasiran eTable 2 uses the original six-person 300-mg baseline median of 285 nmol/L; '
        'main-article Table 1 reports 313 nmol/L for the five-person extended-follow-up group. '
        'Published percentage-change medians were used directly, not reconstructed from either baseline.',
        '## Table S8 Exploratory zerlasiran threshold grid',
        'The post-hoc grid uses the stored cohort medians and the last downward crossing. '
        'Thresholds were evaluated from 35% to 95% in five-point increments. Days are '
        'computational summaries, not one-day measurement precision or individual durations. '
        'A tie or exact observed threshold is distinguished from an interpolated crossing.',
        table(['Threshold (%)','300 mg crossing (day)','600 mg crossing (day)','Ordering'], [
            [r['threshold_pct'],fmt(str(r['crossing_300_day'])),fmt(str(r['crossing_600_day'])),
             'Tie' if r['difference_300_minus_600_day'] == 0 else
             ('300 mg later' if r['difference_300_minus_600_day'] > 0 else '600 mg later')]
            for r in reevaluation['zerlasiran_threshold_grid']]),
        'At 35%, both crossings occur at the observed day 330; at 95%, the 600-mg crossing '
        'is the observed day 90. Other displayed crossings are interpolated. The order '
        'depends on threshold: 300 mg is later at 40–55%, but 600 mg at 60–95%. The change '
        'between 55% and 60% reflects the last-crossing definition around the late 59% '
        'visit, not demonstrated abrupt biological recovery. No threshold is a validated '
        'clinical endpoint. Source: `data/recovery_reevaluation.json`.',
        '## Table S9 Earlier windows and interval interpolation sensitivity',
        'All 13 cohorts are retained for days 15–150, 15–169 and 15–225. Each is a different '
        'calendar estimand. Day 150 precedes the known zerlasiran contributor-count change; '
        'neither earlier endpoint proves complete or fixed participant follow-up. Boundary '
        'values retain linear interpolation. Interior intervals are alternatively held '
        'at their left or right endpoint. These abrupt timing stresses are neither '
        'biological fits, confidence intervals nor unrestricted bounds.',
        table(['Cohort','Window (day)','Linear average (%)','Left step (%)','Right step (%)'], [
            [cohort(r),str(r['start_day'])+'–'+str(r['end_day']),
             fmt(r['linear_average_pct']),fmt(r['left_step_average_pct']),
             fmt(r['right_step_average_pct'])]
            for r in reevaluation['window_and_interpolation_diagnostics']]),
        'For the primary window, maximal absolute endpoint-step changes from linear '
        'integration are 4.12 percentage points for olpasiran, 0.78 for lepodisiran and '
        '6.56 for zerlasiran. These reflect schedules and stored curve shapes, not '
        'comparable measurement precision. Zerlasiran 600 mg retains the higher average '
        'under each matched timing assumption. Stability under the shape stresses in '
        'Table S7 therefore does not establish general interpolation robustness. '
        'All values are derived; no observed measurements or primary estimates are replaced. '
        'Methods, limitations and input hashes are in `data/recovery_reevaluation.json` '
        'and `evidence_reevaluation_2026-10-22.md`.',
        '## Rounding precision diagnostics',
        'Rounding sensitivity was assessed post hoc by varying each whole-percent '
        'table median independently within a closed ±0.5-percentage-point interval, '
        'retaining the visit schedule and linear interpolation. This is a nearest-integer '
        'precision assumption, not a verified publisher rounding algorithm or sampling '
        'uncertainty. Trapezoidal nonnegative weights imply ±0.5 points per average '
        'and ±1 point per between-cohort difference. Over days 7–365, zerlasiran '
        'averages are 64.640% (300 mg) and 64.120% (600 mg); the difference range '
        '−0.480 to +1.520 points includes both orderings. Over days 15–225, '
        'the 300-minus-600 difference remains negative (−4.408 to −2.408 points). '
        'The day 225–365 tail averages are 46.268% and 40.022%. The full-window '
        'reversal is therefore fragile, not lower-dose superiority.',
        'Enumerating 1,024 corner scenarios per dose/threshold gives rounding-only '
        'crossing ranges at 50%, 80% and 90% of days 291.25–293.75, 114.375–118.125 '
        'and 78.333–81.667 for 300 mg, and 200.833–202.5, 150.833–152.5 and '
        '109.286–113.571 for 600 mg. These ranges preserve dose ordering at those '
        'thresholds and are not confidence intervals. Lepodisiran 96 mg reports exactly '
        '90% at days 43 and 57; whether it truly reached 90% is not resolved beyond '
        'published precision. Its observed-threshold label is retained as reported. '
        'At 304 mg, the exact 90% day-197 classification is sensitive, but the later '
        '91% day-225 value preserves the last-crossing bracket. Reproduction: '
        'scripts/check_rounding_precision.py; data/rounding_precision_check.json. '
        'No published observation or primary estimate was replaced.',
        '## Supplementary Figure S1 Zerlasiran observations and threshold sensitivity',
        'Panels a and c show the transcribed median reductions and observed visits for '
        '300 and 600 mg. The day-210 dashed line marks the first 300-mg visit with five '
        'rather than six contributors. Panels b and d pair solid observed-visit brackets '
        'with nominal linear crossing diamonds and offset dotted visit-deletion ranges. '
        'The ranges are neither confidence intervals nor individual persistence durations. '
        'Sources: Nissen 2024 Supplement 3 eTable 2 and `zerlasiran_threshold_sensitivity.csv`.',
        '![Zerlasiran threshold brackets](../figures/supp_threshold_brackets_composite.png)',
        '## Supplementary Figure S2 Observation coverage and response summaries',
        'Panel a shows every stored visit, with day 15–225 shaded. Olpasiran coverage '
        'represents the digitized interval only. Panel b shows observed cohort-summary '
        'maxima (open circles) and reductions at each cohort\'s own final visit (filled '
        'squares). Connecting segments are visual guides, not confidence intervals. '
        'Final visits differ and source means and medians are not inferentially '
        'exchangeable. J denotes Japanese. Sources are the three Figure 1 input CSVs.',
        '![Observation coverage and response summaries](../figures/supp_coverage_response_composite.png)',
        '## Supplementary Figure S3 Exploratory recovery shape and deletion diagnostics',
        'Panels a–b compare stored zerlasiran medians with equal-visit decreasing fits, '
        'running minima and reverse running maxima. Panel c compares 50% crossings under '
        'these assumptions. Panel d shows the signed 300-minus-600-mg crossing difference '
        'under four deletion families; zero is a tie, the dashed line is the nominal '
        'difference, and the cross marks the single joint-deletion reversal. Points may overlap. '
        'These are deterministic scenarios, not confidence intervals or individual durations.',
        '![Exploratory recovery robustness](../figures/recovery_robustness_composite.png)',
        '## Reproduction and validation limits',
        'Run `python3 scripts/build_supplementary_draft.py --check` to verify this draft '
        'against its current generating inputs. The public v1.0.0 calculation sequence '
        'regenerated all 30 data files byte-identically; its Git-dependent wrapper is not '
        'intended for an uncommitted extracted ZIP. The private publication rebuild uses '
        '`scripts/rebuild_publication.py` in a disposable source-only extraction. It adds '
        'figure and Word generation and the separate synthetic validation in Supplementary '
        'Material 2. See PUBLICATION_REBUILD.md for environment and execution details. '
        'These checks establish computational reproducibility, not independent source validation. '
        'Olpasiran remains approximate exploratory evidence, with AI-assisted extraction '
        'and sole-author source review. No independent second-reader extraction or recorded '
        'numerical author-repeat comparison was performed; no additional human reading is '
        'planned. The blank optional author-repeat template is not a completed reading. '
        'A nonblinded AI visual recheck of the supplied original figure differed by at most '
        '1.22 percentage points per selected point and about 0.53 percentage points in '
        'time-averaged reduction; primary inputs were retained. Overlapping markers remain '
        'unresolved. The supplied PDF differs in checksum from the historical source file; '
        'article identity and figure content were checked without asserting byte identity. '
        'Coordinates and provenance are in olpasiran_ai_visual_recheck_2026-10-23.md. '
        'AI-assisted source extraction and software checks do not establish human repeatability.',
        'The detailed decision register is `reproducibility_decisions.md`; its decision '
        'identifiers correspond to manuscript Figure 2. The public numerical release has '
        'PUBLIC_MANIFEST.json; the private source-only rebuild archive has REBUILD_MANIFEST.json '
        'and generates outputs/rebuild/rebuild_report.json. Source publications '
        'and supplements must be obtained separately under applicable terms. Public '
        'distribution, final supplementary packaging and journal formatting remain '
        'subject to author and rights review.'
    ]
    return '\n\n'.join(sections) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    content = build()
    if args.check:
        if OUT.read_text(encoding='utf-8') != content:
            raise SystemExit('Supplementary draft is stale; regenerate and review')
        print('Supplementary draft verified: 9 tables; 3 figures; threshold-grid and timing diagnostics included')
    else:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(content, encoding='utf-8')
        print(f'Wrote {OUT}')


if __name__ == '__main__':
    main()
