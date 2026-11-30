# Clinical pharmacodynamic persistence after single-dose LPA-targeting GalNAc-siRNA: a source-audited descriptive benchmark

**Expanded author-review manuscript — not submission ready.** Revised on 28 October 2026 for pharmacist readers, with fuller literature context, research questions, methods and practical interpretation. This version supersedes the shortened text but does not claim journal-length clearance. The author reported source review; independent second digitization was not performed. Access and submission decisions remain open in `submission_readiness.md`.

## Title-page details

**Author:** Carlos Victor Montefusco-Pereira

**Corresponding author:** Carlos Victor Montefusco-Pereira; cmontefusco@gmail.com

1. Independent Researcher in Data Science and AI for Pharmaceutical Industry; Berlin, Germany; cmontefusco@gmail.com.
2. Member of Brazil-Africa Group for Scientific Research and Writing (GPEC), Portuguese-Speaking African Countries (PALOPs); Federal University of Ceará (UFC), Fortaleza, Brazil.

**ORCID:** https://orcid.org/0000-0003-4167-4653

The contact details, membership description and ORCID were supplied by the author on 2026-10-16. The second entry describes membership; it does not independently establish employment at UFC.

## Structured abstract (European Journal of Clinical Pharmacology)

**Purpose:** To describe single-dose lipoprotein(a) [Lp(a)] suppression and recovery for olpasiran, lepodisiran, and zerlasiran using traceable published cohort summaries.

**Methods:** Visit-level lepodisiran and zerlasiran medians were extracted from trial supplements; olpasiran means were approximately digitized from a separate phase 1 figure. Analyses included observed maximum reduction, cohort-summary threshold status, and trapezoidal area under the percent-reduction curve (AUEC). The shared day 15–225 window allowed descriptive area comparisons for cohorts with full coverage. Figure-reading tolerance and unobserved final threshold crossings were retained.

**Results:** Five olpasiran, six lepodisiran, and two zerlasiran single-dose cohorts contributed longitudinal summaries. In the shared window, time-averaged reduction was approximately 86.1% and 88.0% for Japanese and non-Japanese olpasiran 75 mg, and 95.8% for olpasiran 225 mg (digitized means); 93.8% and 96.7% for lepodisiran 304 and 608 mg; and 76.7% and 80.2% for zerlasiran 300 and 600 mg (table-derived medians). Lepodisiran 608 mg remained 94% below baseline at day 337; zerlasiran 300 and 600 mg remained 30% and 29% below baseline at day 365. Lepodisiran 4 mg lacked day-225 follow-up and was excluded from shared-window AUEC.

**Conclusion:** Published summaries show months-long Lp(a) suppression after single doses. They describe clinical pharmacodynamic persistence, not intracellular drug or RISC residence. Differences in dose, populations, source precision, and mean-versus-median reporting preclude causal chemistry explanations or head-to-head ranking.

**Keywords:** lipoprotein(a); small interfering RNA; clinical pharmacodynamics; drug persistence; secondary analysis.

## Introduction

### Clinical context and the meaning of persistence

Lipoprotein(a), or Lp(a), is a blood lipoprotein whose concentration is strongly influenced by inherited variation. It contains apolipoprotein(a) attached to an apolipoprotein B-containing particle. Elevated Lp(a) is relevant to the assessment of atherosclerotic cardiovascular disease and aortic stenosis risk [8]. Lowering this biomarker, however, is not the same as demonstrating fewer myocardial infarctions, strokes or other clinical events.

The National Lipid Association recommends using Lp(a) measurement within cardiovascular risk assessment and management [13]. This study instead uses 50%, 80% and 90% reductions from baseline to describe the time course of a response. These reference levels are not clinical treatment targets.

Hepatocyte-targeted siRNA therapies reduce production of apolipoprotein(a), the LPA-encoded protein required for Lp(a) assembly [1–4]. Olpasiran, lepodisiran and zerlasiran target this pathway, but their early-phase trials differ in population, dose and reporting. I reconstructed their selected single-dose cohort trajectories to assess what published summaries establish about pharmacodynamic persistence.

Small interfering RNA reduces production of its target protein through RNA interference inside cells. N-acetylgalactosamine (GalNAc) helps deliver these therapies to liver cells. The RNA-induced silencing complex (RISC) uses the siRNA guide strand to recognise the target RNA [1]. Blood Lp(a) measurements show the resulting response, but do not measure how much siRNA remains inside cells or how long RISC remains active.

In this manuscript, pharmacodynamic persistence describes how long Lp(a) lowering remains evident after a single dose. It is assessed from published group means or medians, not individual responses. It does not describe drug residence in the body or treatment adherence. The strongest response, the response at the last visit and the time at which lowering falls below a specified level answer different questions. A time-averaged reduction describes the amount of lowering over a period, not a duration in days. Any persistence estimate therefore needs a stated definition and follow-up period.

### What previous trials establish and what remains unclear

The phase 1 publications supply different types of evidence. Koren et al. established early olpasiran clinical and preclinical context [1]. Sohn et al. reported single-dose olpasiran responses in Japanese and non-Japanese participants, with longitudinal means available in a figure [2]. Nissen et al. reported lepodisiran dose cohorts with tabulated medians and extended observation [3]. The zerlasiran report combined single-dose extended follow-up with a separate multiple-dose component [4]. These studies establish observed responses within their own designs; differences between their published curves do not isolate a drug-specific cause of longer action.

ALPACA evaluated placebo-adjusted time-averaged lepodisiran response [5], while the OCEAN(a)-DOSE extension examined recovery after repeat dosing [6]. These results cannot be combined directly with unadjusted responses after one injection. Published comparative reviews also assess siRNA efficacy and durability [7,9–11]. They provide context, but the interpretation of each curve still depends on when samples were taken, who contributed at each visit and whether means or medians were reported.

Other studies include a Japanese single-dose zerlasiran trial [12] and a phase 1 Kylo-11 trial with conditional extended follow-up [14]. The Kylo-11 abstract was reviewed, but its values were not extracted. The present study examines a stated selection of sources, not all current siRNA therapies.

Researchers developing long-acting RNA therapies need to know whether follow-up is long enough to observe recovery and where more blood samples are needed. The intended users of this analysis are researchers planning clinical trials and developing pharmacodynamic models. I examined how different sampling schedules and reporting methods [2–4] affect the interpretation of Lp(a) lowering after one dose. The aim is to identify gaps in the evidence before follow-up periods, sampling times or possible dosing intervals are investigated.

### Research questions and intended use

The research gap addressed here is how to interpret persistence when the available reports use different visits, follow-up periods and group summaries. Three problems remain in the selected evidence. Recovery may fall between widely spaced samples or remain unobserved at the last visit. The same curve can suggest different durations when a different threshold or averaging period is chosen. Approximate figure readings, changing participant counts and assay limits also restrict what can be concluded. Existing efficacy comparisons [7,9–11] do not make these source-specific limitations disappear.

The proposed contribution is a reproducible analysis that connects each persistence statement to its source measurements and tests which conclusions depend on analytical choices. It combines observed crossing intervals, averages over supported periods and explicit records of unavailable estimates. The contribution is this documented application to the selected siRNA evidence, not a new calculation method or proof that no similar analysis exists. Its aim is to distinguish findings that remain stable under the stated checks from those that require more measurements.

I asked four questions. How large was the observed reduction, and how much remained at the last visit? Was recovery below each reference level observed before follow-up ended? How much lowering was recorded over the same period across eligible groups? How did the answers change when the calculation used different visits, thresholds or assumptions between measurements? These questions concern the interpretation of published data. This is not a real-world effectiveness study and does not determine individual dosing.

## Methods

### Study design and unit of analysis

I analysed the published mean or median for each dose group at each visit. Individual participant records were unavailable. The participants contributing to a median could change between visits, so a line joining these values does not describe one person's response. No hypothesis tests, comparative confidence intervals or causal comparisons between drugs were calculated.

A mean is the arithmetic average across contributors at a visit. A median is the middle of the ordered responses, or the average of the two central values when the count is even. These summaries need not agree, especially in small groups. The interquartile range (IQR) describes the middle half of the observed responses. It describes their spread, not the precision of a derived crossing or average. Keeping these source statistics distinct is essential to reading the figures and tables.

This was a descriptive analysis of selected sources, not a registered systematic review. The main calculations were the largest observed reduction, the final response, threshold status and area from day 15 to day 225. Later checks varied the observation period, omitted visits, changed curve shape or thresholds, and tested rounding. These were exploratory analyses without a prospective protocol.

### Source selection and extraction

This descriptive secondary analysis used selected published aggregate summaries, not a systematic literature sample. Sources were selected for accessible longitudinal single-dose data, not favorable effects (Table 1 [2–4]). Koren et al. (NCT03626662) provided context only because the available material lacked an extractable visit-level series [1]. Repeat-dose cohorts were excluded. Source statistics and reporting media were preserved rather than pooled.

**Table 1.** Selected quantitative single-dose sources and observation windows [2–4].

| Source | Plotted active cohorts (n) | Single doses | Cohort statistic and source | Longitudinal visits used |
|---|---:|---|---|---|
| Sohn olpasiran, NCT04987320 | 27 across five cohorts | Japanese 3, 9, 75, 225 mg; non-Japanese 75 mg | Mean; Figure 3 digitized | Days 15–225 |
| Nissen lepodisiran, NCT04914546 | 36 across six cohorts | 4, 12, 32, 96, 304, 608 mg | Median; Supplement 3 eTable 4 | Days 2–197 to 337, varying by cohort |
| Nissen zerlasiran, NCT04606602 | 12 across two extended cohorts | 300, 600 mg | Median; Supplement 3 eTable 2 | Days 7–365 |

The counts refer to active cohorts at their initial plotted visits, not a
common analysis population. The zerlasiran 300 mg cohort falls from six to
five contributors from day 210, so its late median curve also reflects
changing cohort composition.

Sohn enrolled healthy Japanese and non-Japanese participants without an Lp(a) entry threshold [2]. Lepodisiran participants had no known cardiovascular disease and Lp(a) ≥75 nmol/L or ≥30 mg/dL [3]; zerlasiran single-dose participants were healthy with Lp(a) >150 nmol/L [4]. The latter publication's ASCVD repeat-dose component was excluded. I did not adjust for baseline differences, convert mass to molar concentrations or equate milligram doses across molecules.

Olpasiran was retained as approximate, exploratory quantitative evidence. Sohn Figure 3 was calibrated against its percentage-change axis and five mean curves were digitized at days 15, 29, 57, 85, 113, 155, and 225, with AI assistance as disclosed below. Two overlapping 75-mg day-57 markers remain ambiguous. Calibration coordinates, local colour checks and reading tolerances are retained; earlier visits were not digitized. I reviewed the source material. No independent second-reader extraction or recorded numerical author-repeat comparison was performed.

A separate AI-assisted extraction scanned coloured pixels across the full figure height at each visit, without loading the primary coordinate file. It estimated centres from coloured error-bar extents using NumPy and Pillow. The first version fragmented some error bars; a source-guided revision allowed larger colour gaps. Both readings were locked before numerical comparison. Prior exposure to the figure and earlier results prevents calling this check blinded or independent. Four points remained unresolved by this method and were not imputed or substituted into the primary inputs. Supplementary Material 1 documents the calibration, failed attempt, unresolved points and comparison.

Lepodisiran and zerlasiran medians were transcribed from the tables in Table 1, retaining cohort, visit and assay below-quantification (BLQ) flags. Rendered-page checks and Poppler PDF-text comparisons covered 107 lepodisiran visit rows, seven flagged-visit records, 20 zerlasiran single-dose rows and 27 secondary repeat-dose rows. Repeat-dose rows remained separate from the single-dose analysis. The audit checked 726 stored fields, including derived consistency checks and repeated group labels, with no mismatches. These are not 726 independent measurements. Lepodisiran's six-person enrolment label does not establish six contributors at every visit. This audit does not validate patient-level measurements or constitute independent olpasiran digitization.

Lepodisiran follow-up could stop according to individual response [3]. Six participants were enrolled per active-dose group, but this does not establish six contributors at every visit. The article specifies late-summary suppression with fewer than three contributors in Methods and fewer than four in the Figure 3 caption; I retained this source inconsistency without selecting a cutoff. Its reported Lp(a) assay limit was 6.6 nmol/L, and values below that limit were imputed as half the limit. I retained published summaries rather than attempting participant-level re-imputation.

### Data preparation and source traceability

Three CSV files supplied the numerical analysis: `olpasiran_sohn_figure3_pixels.csv`, `lepodisiran_etable4_single_dose.csv` and `zerlasiran_etable2_single_dose.csv`, all in `data/`. The olpasiran file stores selected image coordinates. It is not output from an automated curve-tracing model. `scripts/calculate_olpasiran_figure_metrics.py` converts those coordinates to percentage changes and calculates observed responses. The lepodisiran and zerlasiran files contain transcribed table values. Their corresponding scripts, `calculate_lepodisiran_metrics.py` and `calculate_zerlasiran_metrics.py`, calculate maxima, final responses and threshold summaries. Source locations and file hashes are recorded in `sources_manifest.csv`.

Each record identified the drug, trial, dose, population where reported, study day, mean or median, and source location. A reported change of −80% became an 80% reduction. I used the published percentage changes directly because percentages calculated from separate median concentrations need not match median participant changes. Visits were ordered by day within each dose group. Equal milligram doses of different drugs were not assumed to give equal exposure.

Olpasiran calculations use the retained pixel readings rather than re-digitizing a newly scaled image for each analysis. In the calibrated raster, the zero-change and −100% reference levels correspond to vertical pixel coordinates 128 and 579; their separation is 451 pixels. Thus a curve point's downward distance from the zero reference, divided by 451 and multiplied by 100, gives its estimated percentage reduction. Five curves at seven selected visits yield 35 readings. The calibration applies to that retained raster only, not to an image resized by a reader. Its provenance and coordinates are retained with the input files.

Published whole-number percentages were retained as reported. BLQ means below the assay's lower quantification limit, not zero concentration or complete suppression. I recorded participant counts where available and did not substitute the number enrolled for missing visit counts. Checking a table confirms what the publication reports, not the accuracy of the original measurements.

### Response measures and handling of follow-up

The 50%, 80% and 90% thresholds were descriptive, not validated benefit or redosing criteria. The common day 15–225 window follows olpasiran's digitized coverage, not optimization of an effect estimate. Exploratory day 15–180 and day 15–197 windows assess shorter periods; the latter includes the shorter lepodisiran 4-mg series. Neither supplies its unavailable day-225 response.

The observed maximum was the largest published group mean or median. It was not an average of each participant's maximum or a fitted maximum-effect parameter. For each reference level, I recorded the last visit at or above it. When tabulated values fell below that level, I estimated the crossing day by joining adjacent observations with a straight line. If more than one downward crossing occurred, I retained the last. These days describe the group curve, not how long each participant remained above a threshold. No recovery half-life or intracellular residence time was estimated.

Threshold status was separated into three main situations. If no sampled value reached a threshold, it was recorded as not reached at observed visits; an unsampled peak cannot be ruled out. If the final value remained at or above the threshold, recovery below it was unobserved through that visit. Otherwise, the last pair of adjacent visits going from at or above to below the threshold supplied the recovery bracket. An exact observed threshold was distinguished from an estimate lying between visits. For olpasiran, threshold interpretation remained at the observed-visit level rather than generating precise crossing times from approximate figure readings.

For a tabulated curve falling from reduction R1 at day t1 to reduction R2 at day t2, the linear crossing of threshold T was calculated as t1 + (R1 − T)/(R1 − R2) × (t2 − t1). This assumes a straight line only within that observed bracket. For example, zerlasiran 300 mg fell from 59% at day 270 to 35% at day 330. Its 50% crossing is therefore 270 + (59 − 50)/(59 − 35) × 60 = 292.5 days. The measured information is the 270–330-day bracket; 292.5 is a calculation, not an additional observation. Using the last downward crossing also means that a later rise above a threshold can change the result. It does not establish uninterrupted suppression from the first dose to that crossing.
For zerlasiran, each estimated crossing was reported alongside the two visits containing it. I then removed each eligible visit after the peak, one at a time, and recalculated the last crossing. The peak and final visit were retained. The minimum and maximum across the five checks per dose and threshold show sensitivity to missing visits. They are not confidence intervals and do not measure participant variability or the effect of changing group membership.

I calculated the area under the effect curve (AUEC) from day 15 through day 225 using the trapezoidal method, then divided by 210 days to obtain the time-averaged reduction. Boundary values were estimated by a straight line only when they lay between observed visits. No response was projected beyond the last visit. The area under a group median curve is not the median of individual areas. The olpasiran reading tolerance describes uncertainty in reading the figure, not a clinical confidence interval.

For each adjacent pair of observations within the window, trapezoidal area equals the interval in days multiplied by the average of the two endpoint reductions. The interval contributions were summed, including interpolated boundary values where necessary. The resulting unit is percentage-days. Dividing by the window length returns a percentage that is easier to interpret. For zerlasiran 300 mg, 16,116.6 percentage-days divided by 210 gives approximately 76.7% time-averaged reduction. This does not mean that the cohort had a 76.7% reduction at every visit or that any participant spent 76.7% of the time below a target.

An arithmetic average of the visit percentages would give equal importance to closely spaced and widely spaced visits. Trapezoidal integration instead accounts for elapsed time, but relies on the interpolation assumption over gaps. The primary window excludes onset before day 15 and recovery after day 225. The 4-mg lepodisiran series ends at day 197, so its full-window area is unavailable even though its observed responses remain informative. No missing tail was assigned a value of zero, carried forward or borrowed from another dose.

### Sensitivity analyses and their interpretation
Exploratory area checks used days 15–180 and 15–197 and deleted each interior visit in turn, retaining visits at or outside window boundaries. Unlike the post-peak crossing check, this could remove peaks or change interpolated boundary values. These diagnostics assess window and visit dependence, not sampling uncertainty.

The decision register records source checks, exclusions and fallbacks, including insufficient day 15–225 coverage (Online Resource 1 and accompanying reproduction documentation).

Olpasiran point-reading tolerances of 3 or 5 percentage points were assigned according to visual overlap in the rasterized plot. Their integrated area equivalents are reported as reading tolerances, without treating them as participant variability or sampling error. The two unresolved 75 mg day-57 markers were also replaced separately by alternative local colour peaks to assess the effect of marker placement.

Cohort sizes, visit-specific zerlasiran denominators, lepodisiran BLQ flags and visit-level IQRs were audited; these cannot supply sampling intervals for derived measures without longitudinal participant data. Curves remain unadjusted. Placebo-adjusted AUECs were not derived: the selected Sohn figure lacks a matched placebo curve, lepodisiran placebo coverage ends before day 225, and late zerlasiran placebo summaries have three contributors. A difference of arm medians is not a median participant-level treatment contrast.

Further exploratory checks tested whether later rises in a curve changed the findings. I compared the original curves with alternatives that could only stay flat or fall after the peak. I also removed visits from one or both dose groups, tested thresholds from 35% to 95%, and changed assumptions about the response between measurements. These checks describe the effect of calculation choices, not biological variability or confidence bounds. Online Resource 1 provides complete methods and results (Tables S1–S9; Figures S1–S3).

The shape checks start at the first observed maximum and leave earlier values unchanged. Decreasing isotonic regression uses the pool-adjacent-violators algorithm to find a nonincreasing least-squares fit with one equal weight per visit. It does not weight by participant count or measurement precision. The running minimum replaces a post-peak value by the smallest value seen since the peak, removing later upward rebounds. The reverse running maximum replaces it by the largest remaining post-peak value. These alternatives ask whether upward fluctuations drive a finding; they are not corrections to the published data and are not plausible extreme patient trajectories.

The threshold grid evaluates 35% through 95% in five-percentage-point steps using the same last-crossing rule. Joint deletion pairs combine one eligible omitted visit from each zerlasiran dose; matched deletions omit the same study day from both. These are distinct questions from deleting a visit in only one cohort. The interval-timing check retains linearly interpolated window boundaries but holds each interior interval at either its left or its right endpoint. Those abrupt step alternatives test the effect of timing within gaps; they do not bound every possible path between observations.

For reporting-precision sensitivity, each whole-percent table median was varied independently within ±0.5 percentage points under an assumed nearest-integer reporting model. This assumption is not a verified rounding procedure used by the publishers. Nonnegative trapezoidal weights limit the corresponding shift in a time average to ±0.5 points and in a difference of two averages to ±1 point. Zerlasiran crossing checks enumerated 1,024 endpoint combinations per dose and threshold. These precision scenarios were kept separate from olpasiran reading tolerance, visit deletion and clinical sampling uncertainty; none supplies a statistical confidence interval.

### Software and code implementation

The numerical calculations were implemented in custom Python scripts using the standard library, including `csv`, `json`, `collections`, `itertools` and `hashlib`. Numerical reproduction was tested under Python 3.12.2 and 3.12.14. No statistical fitting package, machine-learning model or random sampling was used for these calculations. Decreasing isotonic regression was implemented directly, rather than called from an external library. The numerical release and its exact version are identified in the Data availability statement.

`scripts/calculate_common_window_auec.py` implements linear interpolation in `interpolate()` and trapezoidal integration in `trapz()`. It reads the three input files, sorts visits within each drug, trial, dose and population, checks that observations cover both window boundaries, and writes `data/common_window_auec_day15_225.csv`. `scripts/calculate_auec_sensitivity.py` uses a separate segment-clipping implementation, `integrate()`, to repeat the area calculation for each window and omitted visit. It checks agreement with the primary area and time average within 0.051 at their stored precision. This checks two implementations of the calculation, not two independent readings of the clinical data.

`scripts/calculate_threshold_sensitivity.py` locates downward crossings with `crossings()`, using the rule that the left response is at or above the threshold and the right response is below it. `scripts/explore_recovery_robustness.py` implements the pool-adjacent-violators algorithm in `pava_decreasing()`, the two running-extreme curves and the paired visit-removal checks. `scripts/reevaluate_recovery_evidence.py` applies the imported `threshold_result()` function across the threshold grid and implements left- and right-endpoint assumptions in `step_average()`. `scripts/check_rounding_precision.py` enumerates all combinations of positive and negative half-point offsets using `itertools.product`. These analyses use fixed inputs and exhaustive stated scenarios, so no random seed is required.

Plotting was separate from numerical calculation. The recorded plotting environment used matplotlib 3.10.6, NumPy 1.26.4 and Pillow 10.4.0, with direct versions listed in `requirements-figures.txt`. `plot_single_dose_pd.py`, `plot_decision_tree.py`, `plot_evidence_composites.py` and `plot_recovery_robustness.py` generated the plots and decision tree. Source-table audits used Poppler PDF text extraction through `audit_source_tables.py`, alongside visual checks. The local colour check used NumPy and Pillow in `check_olpasiran_pixel_colors.py`; it supported review of selected pixels and did not independently extract the curves. Figure-generation and source-audit scripts are not included in the public numerical release. A separate complete Python dependency list, `requirements-publication-lock.txt`, supported a fresh local publication rebuild; cross-platform portability was not established.

### Reproduction and validation

Inputs, scripts and output tables are retained with a record of analysis decisions. The scripts `calculate_common_window_auec.py`, `calculate_threshold_sensitivity.py` and `check_rounding_precision.py` calculate the common-period area, zerlasiran crossings and rounding checks. The script `run_reproducibility_check.py` reruns the analysis in a clean copy and checks whether output files change. Tests check calculation behaviour, while a separate audit compares manuscript numbers with the saved results. These checks establish computational consistency, not independent extraction or clinical validity.

To reproduce the public numerical release, a reader should use a disposable extracted copy, run the 13 scripts in the order listed under `CALCULATE` in `scripts/run_reproducibility_check.py`, and compare the regenerated `data/` files with the SHA-256 hashes in `PUBLIC_MANIFEST.json`. The scripts overwrite derived CSV and JSON files. The Git-dependent wrapper itself should not be run on an uncommitted extracted archive because its local editorial checks are not all distributed. Public-release verification reran the calculation sequence in a disposable extraction and found all 30 data files byte-identical. This does not repeat the original extraction from publisher figures or tables.

The literature update used publication and bibliographic pages, including trial reports and clinical statements. It was not an exhaustive search with duplicate screening or a formal risk-of-bias assessment. The quantitative source set and primary inputs were unchanged.

An expanded publication package was also rebuilt in a clean local directory using pinned dependencies, without access to private source publications. Its 28 execution stages completed, and all 30 clinical numerical data files remained byte-identical. Numerical, figure and document stages were separated in `scripts/rebuild_publication.py`. This demonstrates regeneration from the retained aggregate inputs in the tested environment, not re-extraction from the publications or cross-platform portability. The expanded package remains private pending a curated release.

### Controlled validation with synthetic curves

I saved a local validation protocol before implementing or running a deterministic simulation. It was not externally preregistered. The question was how visit spacing, coverage and integer rounding affect the existing crossing and average calculations when the continuous response is known. Six specified curves, four schedules, three coverage settings and two precision settings gave 144 scenarios. The curves included linear and exponential recovery, a plateau, a low peak and a brief dip. I compared `average()` and `threshold_result()` with exact continuous-curve integrals and crossings at 50%, 80% and 90%, and over days 15–225 and 15–365. All 432 threshold and 288 averaging evaluations were retained. Unsupported windows had to return no estimate; exact vertex-sampled piecewise-linear calculations had to agree within 1e-9. These were software checks, not clinical acceptance criteria. Supplementary Material 2 provides the protocol, results and limitations; the separate script is `scripts/validate_workflow_simulation.py`.

In a separate post-hoc simulation audit, `scripts/audit_simulation_reference.py` checked analytic reference averages using midpoint numerical integration with 10,000 subdivisions per continuous segment and checked crossing times by bisection. The tolerances were 1e-6 percentage points and 1e-9 days, respectively. It also compared regenerated CSV records with stored values and tested rounding of the same sampled trajectory separately from sampling error. This audit shared curve definitions and sampling code with the simulation runner; it was not an independent implementation of the complete workflow.

### Use of generative AI

OpenAI Codex assisted with analysis planning, coding, source review, manuscript drafting and editing, formatting and figure preparation under author direction. This exceeded copy editing. Computational checks and the nonblinded visual recheck did not independently verify olpasiran digitization. I reviewed the source material and remain responsible for interpretation and final approval; no independent human second-reader extraction was performed.

## Results

### Observed suppression and follow-up

Thirteen active-dose cohorts contributed to the trajectory analysis: five olpasiran, six lepodisiran and two zerlasiran cohorts. Twelve supplied observations bracketing the entire day 15–225 area window. The remaining cohort, lepodisiran 4 mg, was retained in the trajectory and threshold inventories but not assigned an unsupported primary-window area. The distinction matters because excluding an unavailable calculation is not the same as excluding an unfavorable response.

Figure 1 displays the single-dose cohort trajectories with separate panels and source labels. Olpasiran Figure 3 showed approximate observed maximum cohort-mean reductions of 56%, 80%, 95%, 95%, and 99% for Japanese 3, 9, and 75 mg, non-Japanese 75 mg, and Japanese 225 mg cohorts, respectively. At day 225, their approximate reductions were 20%, 40%, 68%, 74%, and 90%. The two unresolved 75 mg day-57 marker positions changed their respective day 15–225 time-averaged reductions by no more than 0.24 percentage points under the tested alternatives.

Figure 2 shows how sources were selected, when calculations were possible and why some estimates were left unavailable.

The lepodisiran 304 and 608 mg median curves reached observed maximum cohort-median reductions of 96% and 97%. The 608 mg cohort remained at 94% median reduction at day 337; downward crossings of 50%, 80%, and 90% reduction were unobserved through that visit. This is a final-visit cohort-summary status, not evidence that every participant continuously remained above these thresholds. The 304 mg cohort was at 75% median reduction at day 337. Lower doses had lower observed maxima and earlier recovery, although late follow-up differed by cohort.

The lower lepodisiran doses make the difference between peak and final response particularly clear. Observed maxima were 41%, 59%, 76% and 90% for 4, 12, 32 and 96 mg, respectively. Their final reported reductions were 16% at day 197, 33% at day 281, 27% at day 337 and 58% at day 337. Thus the final values do not form a strictly dose-ordered sequence, and the unequal final days prevent treating them as a common-time dose-response comparison. These are complete cohort summaries in Table S5, not newly measured endpoints.

The zerlasiran 300 and 600 mg median curves reached observed maximum cohort-median reductions of 96% and 98% and were at 30% and 29% reduction at day 365. Late visits showed recovery and some nonmonotonicity, making threshold estimates sensitive to definition and visit spacing.

At day 365 the source IQRs for percent change were −51% to −18% (300 mg, n=5) and −39% to −7% (600 mg, n=6), compared with a placebo median increase of 14% (IQR 13% to 15%, n=3). These are separate published arm summaries, not placebo-adjusted individual effects. The 300-mg active cohort had six contributors through day 150 and five at the subsequent reported visits.

### Threshold brackets and sparse-visit sensitivity

The threshold inventory contains 39 cohort-by-threshold records, including thresholds not reached and crossings still unobserved at final follow-up. Lepodisiran 4 mg did not reach 50%, 80% or 90% at its sampled visits. For 12 and 32 mg, the estimated last downward 50% crossings were approximately days 202 and 258. At 96 mg, the median remained above 50% at day 337, but its last 80% crossing was estimated near day 188. At 304 mg, the last 90% and 80% crossings were near days 239 and 304, while its final median remained above 50%. At 608 mg, all three downward crossings were unobserved through day 337. These different statuses should not be collapsed into a single duration label.

Zerlasiran's last downward-crossing brackets span 30–60 days (Table 2). Its nominal 300-mg 50% crossing follows the rise from 51% at day 210 to 59% at day 270. At the 50% threshold, single-cohort or matched-visit deletions do not reverse dose ordering; one of 25 joint pairs does, removing day 270 from 300 mg and day 210 from 600 mg. No joint-pair reversals occur at 80% or 90%. Overlapping marginal ranges do not establish reversal, and scenario counts are not probabilities.

**Table 2.** Zerlasiran threshold-crossing brackets and sensitivity to deleting one interior visit. Source medians are from reference [4]; interpolated days and deletion ranges are derived in this analysis.

| Zerlasiran dose | Threshold | Observed visit bracket (day; reduction) | Linear crossing (day) | One-interior-visit-deleted range (day) |
|---|---:|---|---:|---:|
| 300 mg | 50% | 270; 59% → 330; 35% | 293 | 218–299 |
| 300 mg | 80% | 90; 87% → 150; 71% | 116 | 113–118 |
| 300 mg | 90% | 60; 96% → 90; 87% | 80 | 80–82 |
| 600 mg | 50% | 150; 81% → 210; 45% | 202 | 198–256 |
| 600 mg | 80% | 150; 81% → 210; 45% | 152 | 126–153 |
| 600 mg | 90% | 90; 95% → 150; 81% | 111 | 102–111 |

Table 2 reports cohort-curve perturbations, not patient-level estimates. Rounding to whole days does not imply one-day precision; source values and unrounded calculations accompany Online Resource 1.

For zerlasiran, the threshold changes the apparent ordering. At 90% and 80%, the 600-mg curve crossed later than the 300-mg curve; at 50%, the 300-mg curve crossed later. In the latter calculation, the reported rise to 59% at day 270 generates a later downward crossing even though the 300-mg curve had weaker earlier suppression. The 300-mg 50% estimate varied from about 218 to 299 days under single-visit deletion, whereas the corresponding 600-mg range was about 198–256 days. Those overlapping ranges describe sensitivity of two calculations, not evidence that the true population effects are equivalent or that a difference is statistically significant.

### Common-window magnitude and sensitivity

Table 3 places eligible cohorts on a common calendar window without making the trials statistically exchangeable. Olpasiran remains figure-derived means; the other curves remain table medians. No cross-product test or pooled effect was calculated.

**Table 3.** Area under the cohort-summary reduction curve and time-averaged reduction from day 15 through day 225. Derived from references [2–4]; values are descriptive and retain source-statistic differences.

| Product and cohort | Source statistic | Day 15–225 AUEC (%-days) | Time-averaged reduction (%) |
|---|---|---:|---:|
| Olpasiran 3 mg, Japanese | Digitized mean | 7,521.5 | 35.8 |
| Olpasiran 9 mg, Japanese | Digitized mean | 13,376.1 | 63.7 |
| Olpasiran 75 mg, Japanese | Digitized mean | 18,075.8 | 86.1 |
| Olpasiran 75 mg, non-Japanese | Digitized mean | 18,480.9 | 88.0 |
| Olpasiran 225 mg, Japanese | Digitized mean | 20,127.7 | 95.8 |
| Lepodisiran 4 mg | Table median | Not estimable | Not estimable |
| Lepodisiran 12 mg | Table median | 10,724.0 | 51.1 |
| Lepodisiran 32 mg | Table median | 14,290.5 | 68.0 |
| Lepodisiran 96 mg | Table median | 17,591.0 | 83.8 |
| Lepodisiran 304 mg | Table median | 19,701.5 | 93.8 |
| Lepodisiran 608 mg | Table median | 20,296.5 | 96.7 |
| Zerlasiran 300 mg | Table median | 16,116.6 | 76.7 |
| Zerlasiran 600 mg | Table median | 16,832.3 | 80.2 |

For the olpasiran 75 mg cohorts, the approximate time-averaged reductions carry a heuristic figure-reading tolerance of ±4.1 percentage points; for the 225 mg cohort it is ±3.3 percentage points. These are extraction tolerances, not statistical confidence intervals. The lepodisiran 4 mg cohort ends at day 197 and was not extrapolated to day 225.

Exploratory day 15–180 zerlasiran averages were 82.8% and 88.1% for 300 and 600 mg. Deleting one interior visit changed primary-window averages by at most 1.2, 1.5 and 3.8 percentage points for olpasiran, lepodisiran and zerlasiran, respectively. Online Resource 1 summarizes shorter-window estimates and visit-deletion sensitivity; all 259 deletion scenarios are retained in `data/auec_visit_deletion_scenarios.csv` in the private reproducibility package. Ranges are perturbation diagnostics, not confidence intervals.

Figure 3 separates window choice from visit deletion, retaining mean/median panels. Online Resource 1 provides crossing diagnostics, observation coverage, all 13 cohort summaries and 39 threshold statuses, including unavailable estimates (Figures S1–S2; Tables S5–S6).

Within each source, the common-window averages provide a fuller picture than the largest sampled response. Olpasiran 3 and 9 mg averaged approximately 35.8% and 63.7%; the two 75-mg cohorts averaged 86.1% and 88.0%, and 225 mg averaged 95.8%. Lepodisiran 12, 32 and 96 mg averaged 51.1%, 68.0% and 83.8%, rising to 93.8% and 96.7% at 304 and 608 mg. These within-source gradients are descriptive. The numerical proximity of a digitized olpasiran mean and a lepodisiran median does not demonstrate equivalent clinical exposure or efficacy.

Window dependence was larger for curves that recovered during follow-up. Zerlasiran's averages fell from 82.8% to 76.7% at 300 mg and from 88.1% to 80.2% at 600 mg when the window end moved from day 180 to day 225. In contrast, lepodisiran 608 mg averaged 96.6% over days 15–180 and 96.7% over days 15–225. The latter similarity reflects its observed near-plateau within those periods; it does not show that the effect is permanent. All shorter-window values remain in Table S4 rather than being selected according to which window gives the largest estimate.

### What the robustness checks changed

Removing upward fluctuations from the curves retained the later zerlasiran 300-mg 50% crossing and the higher 600-mg average over the primary period (Table S7; Figure S3). Crossing time and average lowering measure different aspects of the response. These small groups do not show that a lower dose has a stronger biological effect.

The threshold checks showed later 300-mg crossings at 40–55%, later 600-mg crossings at 60–95%, and a tie at 35% (Table S8). Neither dose crossed later at every threshold. Holding the response at either endpoint between visits changed day 15–225 averages by up to 5.2 and 6.6 percentage points for 300 and 600 mg. The higher 600-mg average was retained (Table S9). A result that survives smoothing can still depend on the assumed response between measurements.

Rounding affected the small difference across full follow-up. Over zerlasiran days 7–365, the averages were 64.6% and 64.1% for 300 and 600 mg. The 0.52-point difference could reverse under the rounding assumptions, without removing a visit. The day 15–225 average remained higher at 600 mg. The small full-period difference therefore does not support a lower-dose advantage. The later 300-mg 50% crossing survived rounding, but still depended on the threshold and late visits. Each check addresses a different source of uncertainty.

### Source extraction check

The separate olpasiran method recovered 31 of 35 planned readings; the maximum difference from the primary readings was 1.3354 percentage points, within the existing heuristic tolerances. Both 75-mg day-57 readings, the Japanese 75-mg day-113 reading and the 225-mg day-15 reading remained unresolved by this method. Only the 3- and 9-mg curves supported complete separate averages, differing from the primary full-precision averages by -0.1319 and -0.3001 percentage points. Neither 75-mg curve nor the 225-mg curve was completely reverified. Primary values were retained as exploratory evidence.

### Controlled validation results

The additional numerical audit agreed with all 12 analytic averages within 0.000001 percentage points and all 184 evaluated analytic roots within 1e-9 days. All 728 stored simulation and summary records matched regenerated values, and repeated builds were identical. Across 48 supported pairs, integer rounding changed the average of the same sampled trajectory by at most 0.2283 percentage points, within the 0.5-point bound. This bound does not cover error caused by sparse sampling against the continuous response.

In the synthetic evaluation, all 192 unsupported averaging windows returned no estimate, and all 132 evaluated unrounded monotonic brackets contained the true crossing. However, an irregularly sampled plateau produced a 19.51-day interpolation error within a correct 60-day bracket. Sixty-day sampling missed true peaks, giving 10 observed-versus-continuous status disagreements in 54 threshold evaluations under each precision setting. Integer rounding moved 21 brackets away from the exact crossing across the fixed design. These counts include repeated underlying curves and are not population error rates. They show why a threshold not reached at observed visits need not have been absent between visits, and why reported-value brackets are not confidence intervals. These are synthetic findings, not new clinical observations (Supplementary Material 2, Figure V1).

## Discussion

### Principal findings in clinical pharmacology terms

High peak reductions did not always mean that responses remained high at the last visit. Some recovery crossings lay within wide gaps between measurements, while others were not observed before follow-up ended. The common-period average described lowering only within that period. The apparently later recovery at the lower zerlasiran dose depended on the threshold chosen and did not show a consistent lower-dose advantage.

All three agents showed months-long Lp(a) lowering after one dose in the published phase 1 cohorts. The persistence of a downstream blood biomarker after short plasma exposure is consistent with sustained pharmacological action, but these trials do not measure intracellular guide-strand concentration, target cleavage over time, or RISC residence. Consequently, the clinical curves alone cannot assign persistence differences to GalNAc presentation, sequence, chemical modification, or intracellular trafficking.

### Magnitude and time course answer different questions

Two drugs can show similar peak reductions but different recovery patterns. They can also have similar averages despite different responses over time. The curves, final measurements, crossing intervals and time averages should therefore be read together.

Zerlasiran's final responses were much smaller than its peaks; lepodisiran 608 mg remained close to its maximum, leaving later recovery unobserved. Different final days prevent a matched recovery comparison (Figure S2). Shorter-window averages exclude part of zerlasiran's recovery rather than estimating one true duration more accurately. A crossing describes local recovery, whereas an area summarizes the supported interval and can conceal late change. Figure 3 separates window choice from visit-deletion sensitivity.

### Population selection and relative response

Matching calendar days cannot reconcile the different Lp(a) entry criteria [2–4]. Percentage change does not standardize baseline concentration or establish equivalent absolute lowering. Combining separately reported median baseline concentrations and median percentage changes does not generally recover the median residual concentration. I therefore did not infer absolute target attainment.

Milligram doses cannot be compared directly across drugs because liver delivery and activity may differ. Dividing the response by dose would not solve this problem. Dose patterns within each study are descriptive and do not establish differences between products.

### Sparse crossings and uncertainty

Observed visit brackets are more defensible than interpolated crossing days when visits are sparse. Zerlasiran crossing estimates change under deletion, but a reversal in the tested 50% ordering requires two different simultaneous deletions, not one late visit alone. Matching observation windows cannot resolve population, assay, dose, statistic or source-precision differences. Whether olpasiran 225 mg remained at or above 90% reduction at day 225 is especially sensitive to figure-reading tolerance and is not definitive.

Original eTable 2 confirms the three zerlasiran concentration-versus-percentage discrepancies [4]. Separate marginal medians need not move in opposite directions. The original six-person 300-mg baseline median is 285 nmol/L, versus 313 nmol/L for the five-person extended-follow-up group; published percentage changes were used directly. Counts remain five during the late rise, so earlier attrition alone cannot explain it. Biological causes remain unidentified; source confirmation and visit deletion do not reconstruct participant trajectories.

Lepodisiran's response-dependent follow-up creates possible selection. The 12-mg rise at days 169–197 coincides with six to four observations, and the 96-mg rise at days 281–309 with six to five [3]. Conversely, the 32-mg rise and subsequent 96-mg fall occur with five observations at both visits. Selection is plausible, not proven; count loss cannot explain every change, and equal counts do not establish identical contributors. None of these seven percentage cells has a BLQ footnote. Complete values and source checks are in Online Resource 1. Smoothing cannot identify the missing participants or establish a biological cause.

A calculation can be stable even when it uses a small group or measurements near the assay limit. Visit-level IQRs describe the spread of participant responses. They do not show how uncertain a calculated time average is. Estimating that uncertainty would require information about repeated measurements within participants and who contributed at each visit.

The jump between the 55% and 60% crossing estimates follows from the late 59% reduction at zerlasiran 300 mg. A threshold below that value selects a later part of the curve; a threshold above it selects an earlier part. This explains the calculation without implying an abrupt biological change.

### What has and has not been validated

The source checks confirmed that several unexpected values were present in the publications. They did not explain why the group medians changed. Reproducing the calculations checks the software, not whether the data predict future patients. No separate patient dataset or individual monitoring rule was tested. Smoothing a curve cannot recover missing participants, remove assay limits or correct uncertain figure readings.

The controlled synthetic evaluation tested defined computational behaviour, not clinical usefulness. It confirmed the coverage rule while exposing interpolation error, missed peaks and rounding-sensitive brackets. Its specified curves cannot establish error rates in trial populations or validate the olpasiran reading tolerances. No independent extraction, patient-response distribution or optimal sampling schedule was established.

### Relation to existing evidence

ALPACA's adjusted mean response during days 60–180 precedes its scheduled second injection [5], but differs from the present unadjusted median-curve integral. OCEAN(a)-DOSE recovery follows repeat dosing, with the last injection at study week 36 [6]; study weeks are not elapsed time after that injection. Neither independently validates these reconstructed crossings.

Comparative efficacy and durability have already been addressed [7,9–11]. Only Parikh et al.'s bibliographic record and Wu et al.'s abstract were assessed; complete methodological overlap remains unresolved. I claim no priority for durability comparison. This work contributes an auditable reconstruction of observation coverage and calculation sensitivity, not a new efficacy finding or replacement for systematic synthesis.

### Contextual update before submission

A targeted update on 29 November 2026 identified a lepodisiran report on oxidized phospholipids associated with apolipoprotein(a) and apolipoprotein B [15]. Only its indexed abstract and bibliographic record were reviewed. Its data were not extracted because those biomarker questions differ from the questions studied here. This was a contextual update, not an exhaustive or independently screened review.

### Practical questions and uses

Before reusing a claim that lowering "lasts for months", researchers need to ask what was measured. A strong response at the last visit, responses above a threshold at several visits and a large time average require different interpretations. The workflow helps separate these claims before trial planning or model development.

Consider the lepodisiran 608-mg result as a follow-up planning example, not a patient case. The defensible statement is that the published cohort median was 94% below baseline at day 337 and that recovery below 90% had not been observed by that visit. Further follow-up would be needed to locate recovery below that reference level. It is not defensible to promise that an individual can delay a dose until that day, to assume that all participants remained above 90% throughout, or to infer a clinical benefit of the same magnitude.

For study design, zerlasiran's 30–60-day crossing brackets support considering denser recovery sampling and visit-specific contributor reporting. Lepodisiran 608 mg instead requires longer observation to locate recovery. Neither establishes an optimal schedule.

For pharmacodynamic modelling, the workflow can identify where published summaries lack onset measurements, recovery observations or visit-specific contributor counts. It cannot establish that an aggregate median curve is sufficient to fit an individual-level model, identify pharmacokinetic parameters or predict responses to repeat dosing. No pharmacodynamic model was fitted or validated in this study. The proposed use is an assessment of data adequacy before model development.

Future real-world studies would need the actual injection date, missed or delayed doses, the date and assay of each Lp(a) measurement, absolute concentration as well as percentage change, and the reason for absent measurements. Patient-level repeated observations would allow investigation of recovery-time variability and earlier waning in some patients. These data requirements are proposals for future research, not demonstrated performance in routine care.

The decision tree supports these checks of published evidence. It is not a monitoring or redosing protocol. Overall cardiovascular risk management remains necessary [13]; a group biomarker curve does not establish an individual treatment decision.

### Limitations

In a post-hoc rounding stress, each whole-percent table median varied independently by ±0.5 percentage points while visits and linear interpolation were retained. Over days 7–365, zerlasiran 300 mg had a nominal average reduction of 64.6%, versus 64.1% at 600 mg; the 0.52-point difference could reverse under rounding alone (−0.48 to +1.52 points). The later 300-mg tail offsets its weaker earlier suppression. The primary day 15–225 ordering survived the same stress. These are reporting-precision scenarios, not confidence intervals or evidence of lower-dose superiority. Lepodisiran 96 mg's reported 90% maximum is also threshold-sensitive: reaching exactly 90% is established only at published precision. Full methods and crossing diagnostics accompany Online Resource 1.

The dose groups were small, their membership could change, and individual responses were unavailable. At lepodisiran 304 and 608 mg, 6 and 11 visit medians carry BLQ footnotes. The near-flat responses may therefore be partly limited by assay precision. Means read from figures and medians copied from tables cannot be treated as statistically equivalent. Olpasiran extraction was AI-assisted and reviewed by the sole author, without an independent second reader or a recorded human repeat reading. The additional AI-assisted method recovered only 31 of 35 points and could not completely check the high-dose averages. The day 15–225 area excludes earlier onset and later recovery. These limits prevent product ranking or explanations of how long siRNA remains active inside cells.

Selection depended on accessible data over time. Other relevant groups may have been omitted, and their results could differ. The study therefore describes the selected sources rather than all evidence on LPA-targeting siRNA.

A targeted literature update identified a 2026 single-dose zerlasiran study in 18 Japanese participants with follow-up to day 150 [12]. It was not part of the declared extraction set. Its shorter coverage cannot support the primary day 15–225 area, although it could contribute to a future broader trajectory review. I retained it as contemporary context rather than adding unextracted values or treating another population as validation of these curves.

Pharmacokinetic data, safety, cardiovascular outcomes, adherence and healthcare costs were not analysed. The workflow has not been validated using independent datasets or other RNA therapeutics. Its sensitivity analyses assess the influence of analytical choices and reporting precision; they do not quantify clinical or statistical uncertainty. The results therefore cannot be used to recommend doses, dosing intervals or individual patient monitoring schedules.

The findings have practical implications for clinical trial planning. When two measurements are taken 60 days apart, the exact time at which the cohort response falls below a specified threshold remains unknown; interpolation supplies an assumption-based estimate, not a new observation. When a strong response is still observed at the final visit, longer follow-up is needed to characterise recovery. Researchers can use the workflow to identify these gaps in published data before planning new trials or developing pharmacodynamic models. It may also help identify periods that warrant more frequent blood sampling and assess whether the available evidence is sufficient to investigate longer dosing intervals. Neither an optimal sampling schedule nor a dosing interval was established here; these proposed uses require prospective evaluation.

## Conclusion

Selected published cohort summaries support months-long Lp(a) lowering after single doses of olpasiran, lepodisiran and zerlasiran. Common-window averages, observed threshold brackets and explicit follow-up coverage describe different aspects of that response and should be reported together. Sparse visits can materially affect interpolated crossings, while stable numerical summaries do not eliminate sampling, attrition or assay uncertainty. The analysis supports transparent descriptive reporting and hypotheses for future longitudinal studies, not product superiority, individual persistence durations or clinical redosing recommendations.

The proposed analytical contribution was achieved within the selected source set. The analysis linked persistence claims to observed visits and showed which interpretations changed under the stated checks. Trial investigators and pharmacodynamic modellers can use the outputs to identify missing recovery observations and long gaps between samples. Whether this improves trial planning or model development remains untested. Each persistence claim should state the dose, number of injections, reported statistic, follow-up period and endpoint definition. The analysis does not establish an individual monitoring or redosing schedule.
## Figure legend

**Figure 1.** Single-dose Lp(a) reduction and recovery. Panels a, b, and c show olpasiran mean percent reductions approximately digitized from Sohn et al. Figure 3 (days 15–225), lepodisiran median reductions transcribed from Supplement 3 eTable 4, and zerlasiran median reductions transcribed from Supplement 3 eTable 2, respectively. Distinct line patterns and open marker shapes identify doses in grayscale. The pale dashed vertical line marks day 225, the shared AUEC-window end; the pale dotted horizontal line marks 90% reduction. Curves are cohort-level summaries from separate studies, not individual trajectories. Error bars are omitted because a common uncertainty representation is unavailable.

**Figure 2.** Evidence-processing decision tree, not a clinical dosing algorithm. Table medians and digitized means remain distinct; Koren is contextual only. Olpasiran extraction was AI-assisted with sole-author source review; no independent second reader was used. D01–D16 map to the decision register. Unsupported windows are not extrapolated; failure of primary-window coverage does not exclude observed trajectories or threshold status. Sensitivity checks inform interpretation, not patient-specific redosing.

**Figure 3.** Window choice and visit-deletion sensitivity. Panels a–c display time-averaged reduction for days 15–225 (circles), 15–180 (squares) and 15–197 (triangles), separately for olpasiran approximate means, lepodisiran medians and zerlasiran medians. Lepodisiran 4 mg lacks day-225 coverage. Panels d–f show ranges of changes from the nominal day 15–225 average after removing each eligible interior visit, with zero marked by a dot. Ranges include perturbed curves only and are not confidence intervals. Visits at or outside the integration boundaries are retained; peak visits may be removed. Shorter windows were exploratory and describe different calendar periods, not repeated estimates of a common fixed estimand. J denotes Japanese; non-J denotes non-Japanese. No product ranking or pooled effect is implied.

## Statements and Declarations

**Supplementary Materials:** Online Resource 1 (`ESM_1.pdf`) contains supplementary methods, Tables S1–S9 and Figures S1–S3. Caption: Source selection, area and threshold summaries, sensitivity diagnostics, observation coverage, exploratory recovery shape checks and interpolation and threshold-grid reevaluation. Supplementary Material 2 (`frontiers_supplementary_validation.docx`) reports the separate controlled synthetic validation, including a summary table and Figure V1. Every synthetic scenario is retained in the accompanying validation CSV files, separate from the clinical aggregate inputs.

**Funding:** This research received no external funding.

**Institutional Review Board Statement:** Ethics approval is not applicable to this secondary analysis of published aggregate trial results, involving no new recruitment, participant contact, intervention, identifiable individual data or animal experimentation. Original approvals and consent procedures are reported in the source publications; no new institutional exemption determination is asserted.

**Data Availability Statement:** Analysis code, aggregate numerical inputs, derived results, source attribution and numerical reproduction instructions are publicly available in release v1.0.0 at https://github.com/camontefusco/lpa-sirna-persistence-reproducibility/releases/tag/v1.0.0 (commit `6fe7dee2567d495879c454452aaf27c71dbf3465`). The attached archive includes a file-level SHA-256 inventory; its SHA-256 is `a07cd0ed6f76a6989bf962d54c4e04f5fa6e85aeb2605dfb22cc931e32c91b8b`. Original code is MIT licensed; eligible original derived results are CC BY 4.0, with the third-party exclusions specified in `LICENSE-DATA.md`. These licences do not relicense publisher content or source-derived inputs. Original publications and supplements must be obtained under their applicable terms. Publisher PDFs/images, manuscript drafts, figure-generation scripts, editorial checks and Word-generation dependencies are not included in this computational release. No individual participant data were obtained. Anonymous repository access and archive download were verified on 28 November 2026. The commit and archive checksum identify the cited version; no DOI or independent archival preservation is claimed.

The added publication rebuild, source audit, additional olpasiran extraction check and synthetic-validation code and outputs are retained in a private author-review package. They are not included in public release v1.0.0; public access to these additions remains pending.

**Declaration of generative AI:** The substantive OpenAI Codex assistance is described in Methods. Retained project-session metadata records the model identifiers `gpt-5.6-luna`, `gpt-6-sol` and `gpt-6.1-sol` during October–November 2026. These identifiers are reported as logged; underlying build versions and artifact-level attribution were not recovered. I reviewed the source material and remain responsible for accuracy, interpretation and final approval. No independent second-reader extraction was performed. AI-assisted source checks and software tests do not establish human extraction repeatability.

**Conflicts of Interest:** The author declares no conflicts of interest.

**Acknowledgments:** None.

**Author contributions:** Carlos Victor Montefusco-Pereira conceived and directed the study, defined its scope, reviewed the analyses and interpretation, and critically revised the manuscript. AI assistance is disclosed separately.

## References

1. Koren MJ et al (2022) Preclinical development and phase 1 trial of a novel siRNA targeting lipoprotein(a). Nature Medicine 28:96–103. https://doi.org/10.1038/s41591-021-01634-w
2. Sohn W et al (2022) Pharmacokinetics, Pharmacodynamics, and Tolerability of Olpasiran in Healthy Japanese and Non-Japanese Participants: Results from a Phase I, Single-dose, Open-label Study. Clinical Therapeutics 44:1237–1247. https://doi.org/10.1016/j.clinthera.2022.07.008
3. Nissen SE et al (2023) Lepodisiran, an Extended-Duration Short Interfering RNA Targeting Lipoprotein(a): A Randomized Dose-Ascending Clinical Trial. JAMA 330:2075–2083. https://doi.org/10.1001/jama.2023.21835
4. Nissen SE et al (2024) Single Ascending and Multiple-Dose Trial of Zerlasiran, a Short Interfering RNA Targeting Lipoprotein(a): A Randomized Clinical Trial. JAMA 331:1534–1543. https://doi.org/10.1001/jama.2024.4504
5. Nissen SE et al (2025) Lepodisiran—A Long-Duration Small Interfering RNA Targeting Lipoprotein(a). New England Journal of Medicine 392:1673–1683. https://doi.org/10.1056/NEJMoa2415818
6. O'Donoghue ML et al (2024) The Off-Treatment Effects of Olpasiran on Lipoprotein(a) Lowering: OCEAN(a)-DOSE Extension Period Results. Journal of the American College of Cardiology 84:790–797. https://doi.org/10.1016/j.jacc.2024.05.058
7. Liu S, Wang X, Hu J, Zhao C, Qin X (2025) Comprehensive evaluation of siRNA therapeutics on Lp(a): A network meta-analysis. Diabetes, Obesity and Metabolism 27:3367–3378. https://doi.org/10.1111/dom.16355
8. Kronenberg F, Mora S, Stroes ESG et al (2022) Lipoprotein(a) in atherosclerotic cardiovascular disease and aortic stenosis: a European Atherosclerosis Society consensus statement. European Heart Journal 43:3925–3946. https://doi.org/10.1093/eurheartj/ehac361
9. Parikh N, Shafi N, Kachhadia M et al (2026) 600.05 Comparative Efficacy, Durability and Safety of Olpasiran, Zerlasiran and Lepodisiran For Lipoprotein (a) Reduction: A Network Meta-Analysis. JACC: Cardiovascular Interventions 19(5 Suppl):S56. Conference abstract; bibliographic record only assessed. https://doi.org/10.1016/j.jcin.2026.01.194
10. Wu AX, Wang XJ, Zhao C et al (2026) Comparative efficacy and safety of novel Lp(a)-lowering therapies for ASCVD prevention: A network meta-analysis. Pharmacological Research 227:108178. https://doi.org/10.1016/j.phrs.2026.108178
11. Hu J, Wang J, Zhang H et al (2026) Efficacy and safety of lipoprotein(a)-targeted therapeutics: a systematic review and network meta-analysis. Frontiers in Cardiovascular Medicine 13:1758366. https://doi.org/10.3389/fcvm.2026.1758366
12. Fok H, Harada-Shiba M, Rider D, Owada Y, Rambaran C (2026) A Phase 1 Study Evaluating the Pharmacokinetics, Pharmacodynamics, and Safety of Zerlasiran in Japanese Participants. Journal of Atherosclerosis and Thrombosis 33:1148–1156. https://doi.org/10.5551/jat.66214
13. Koschinsky ML, Bajaj A, Boffa MB et al (2024) A focused update to the 2019 NLA scientific statement on use of lipoprotein(a) in clinical practice. Journal of Clinical Lipidology 18:e308–e319. https://doi.org/10.1016/j.jacl.2024.03.001
14. Sarraju A, Du X, Zhou L et al (2026) Safety and lipoprotein(a)-lowering effects of Kylo-11, a non-canonical, long-duration small interfering RNA targeting lipoprotein(a): a first-in-human, randomised, double-blind, placebo-controlled, phase 1 trial. Lancet 408:899–909. Abstract assessed for contextual update only; no quantitative extraction. https://doi.org/10.1016/S0140-6736(26)01484-4
15. Nissen SE, Navar AM, Krege JH et al (2026) Effect on Lipoprotein(a) Oxidized Phospholipids of Lepodisiran, an Extended-Duration siRNA Targeting Lipoprotein(a). Journal of the American College of Cardiology. Published online August 31, 2026. Indexed abstract and bibliographic record assessed; no quantitative extraction. https://doi.org/10.1016/j.jacc.2026.07.015
