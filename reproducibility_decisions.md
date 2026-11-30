# Reproducibility decision register

Current decision, 23 October 2026: sole-author source review with AI-assisted extraction; no additional human verification planned. No independent second-reader extraction or recorded numerical author-repeat comparison is claimed. This supersedes historical pending-reading statements below. See `verification_status_2026-10-23.md`; Figure 2 now records this route rather than a planned re-read.

This register describes the workflow actually used for the descriptive
single-dose LPA-siRNA benchmark. A failed gate is retained as a documented
exclusion or caveat; it is not silently filled by interpolation or by another
trial. Figure 2 in `outputs/figures/decision_tree.pdf` is a condensed view.

Reevaluation extension, 22 October 2026: D04 retains lepodisiran response-dependent observation, enrolled-versus-contributing n and the unresolved fewer-than-three/fewer-than-four reporting-cutoff discrepancy. D11 includes the threshold grid (Table S8). D13 includes earlier windows and interior interval-step timing stresses (Table S9), preserving linearly interpolated boundaries. The condensed figure now mentions observation rules and timing checks. Primary inputs remain unchanged; failure to retrieve the original source tables remains an unresolved audit gate, not an inferred pass.

Post-hoc extension to the recovery/interpolation gates, 22 October 2026: Table S7 and Figure S3 distinguish shape sensitivity from visit-deletion ordering. A reversal requires one specific pair of different simultaneous deletions in the tested set; neither single-cohort nor matched-visit deletions reverse it. Three shape stresses retain the nominal ordering. See `recovery_robustness_2026-10-21.md` and six linked CSVs. These are supplementary diagnostics within the existing workflow, not a replacement for its source-audit gate or a new primary decision rule.

| ID | Step / decision | Pass path and recorded output | Failure / alternative path | Current disposition and evidence |
|---|---|---|---|---|
| D01 | Define scope before extraction | Human single-dose olpasiran, lepodisiran, or zerlasiran Lp(a) cohort summary; preserve trial ID, dose, population, statistic, visit day. | Preclinical, repeat-dose, or different target: exclude from primary longitudinal comparison; repeat-dose zerlasiran is secondary only. | `analysis_plan.md`; `data/cohort_inventory.csv`; `data/zerlasiran_etable3_multiple_dose.csv`. |
| D02 | Identify source and trial | DOI, study ID, cohort, source location and PDF fingerprint agree. | Ambiguous provenance or SHA-256 mismatch: stop extraction until the source is resolved; never merge NCT03626662 with NCT04987320. | `sources_manifest.csv`; `scripts/verify_source_manifest.py`; `extraction_audit.md`; four primary citations in `manuscript_draft.md`. |
| D03 | Does the source contain visit-level human Lp(a) values? | Route a numerical supplement table to D04. | If no table, test a legible labeled plot at D05. If neither exists, retain only narrative bounds at D06. | Lepodisiran eTable 4 and zerlasiran eTable 2 pass; Koren supplements do not. |
| D04 | Numerical table extraction | Transcribe reported visit, dose, statistic and flags without inventing patient-level data; compare stored fields back to the source PDF tables. | Missing/NA visit: leave absent; do not interpolate an internal unreported point for source transcription. Source/CSV disagreement: correct with an audit note before downstream analysis. | `data/lepodisiran_etable4_single_dose.csv`; `data/zerlasiran_etable2_single_dose.csv`; `scripts/audit_source_tables.py`. |
| D05 | Is a figure usable for point extraction? | Record image provenance, axis calibration, marker pixels, reading tolerance and mean/median label; route to D07. | Unreadable or overlapped point: omit it or flag ambiguity and run a local sensitivity analysis; do not present as exact. | Sohn Figure 3, PDF p. 7; `data/olpasiran_sohn_figure3_pixels.csv`; days 2–7 omitted. |
| D06 | Contextual-only evidence | Keep source-specific qualitative or single-point bounds separate from visit-level metrics. | No T50/T80/T90 or AUEC from bounds alone. | Koren NCT03626662 in `data/olpasiran_public_bounds.csv`; no visit curve from its supplied supplements. |
| D07 | Figure reading quality check | Check marker colour/location and retain original and revised coordinates plus tolerance. | Two day-57 75 mg markers remain overlapped: retain approximate values and test alternate peaks, not a false definitive centre. | 33/35 local checks supported; `data/olpasiran_sohn_figure3_marker_review.csv`; `data/olpasiran_day57_sensitivity.csv`. No independent second extraction. |
| D08 | Cohort eligibility | Single-dose active cohort with at least two observed visits enters longitudinal metric calculation. | Placebo, repeat-dose or only a narrative maximum: do not mix into single-dose curves. | Five Sohn, six lepodisiran and two extended zerlasiran cohorts in main trajectory plot. |
| D09 | Preserve source statistic | Label olpasiran figure series as approximate means and supplement series as medians. | Incompatible statistics: do not pool or infer a participant-level median AUEC. | `data/common_window_auec_day15_225.csv` retains `summary_statistic` and `evidence_type`. |
| D10 | Calculate within-cohort effects | Reduction = negative reported percent change, or `(pixel_y − 128) × 100 / 451` for Sohn; observed Emax is maximum of available visits. | No visit-level trajectory: metric blank/not estimable; do not substitute a reported overall maximum as a visit. | `scripts/calculate_olpasiran_figure_metrics.py`, `scripts/calculate_lepodisiran_metrics.py`, `scripts/calculate_zerlasiran_metrics.py`. |
| D11 | Cohort-summary threshold crossings at 50/80/90% | Report last observed visit at/above threshold and, for table curves, the adjacent below-threshold visit; interpolate a descending crossing only as descriptive. Zerlasiran has one-interior-post-peak-visit deletion ranges for sparse-visit sensitivity. | Threshold never reached: blank. Still above at final visit: unobserved crossing through that day. Olpasiran has no interpolated plot crossing; a final threshold near reading tolerance is labeled uncertain. Neither bracket nor interpolation is an individual duration. | Product metric CSVs; `scripts/calculate_pd_censoring_summary.py` generates 39 threshold decisions; `scripts/calculate_threshold_sensitivity.py` generates six zerlasiran visit-bracket diagnostics in `data/zerlasiran_threshold_sensitivity.csv`. |
| D12 | Shared window coverage | For day 15–225 AUEC, require an observation on/before day 15 and on/after day 225; interpolate only window boundaries between observed visits. | If either boundary is outside observation, set `insufficient_follow_up`; do not extrapolate. | Lepodisiran 4 mg ends day 197 and is excluded; all other 12 cohorts pass. `scripts/calculate_common_window_auec.py`. |
| D13 | Integrate eligible curve | Trapezoidal AUEC of cohort-summary reduction curve; divide by 210 days for time-averaged reduction. For Sohn, integrate the point-reading tolerance separately. | No common-window AUEC for failed D12. Reading tolerance is not a statistical confidence interval. | `data/common_window_auec_day15_225.csv`; `data/olpasiran_day57_sensitivity.csv`. |
| D14 | Compare and interpret | Display source-labeled panels and descriptive same-window values. | Different doses, populations, assay/reporting and mean-versus-median: no pooled estimate, product rank, chemistry causality or intracellular residence claim. | `outputs/figures/single_dose_pd_curves.png`; `manuscript_draft.md`. |
| D15 | Reproduce and validate files | Rerun scripts in README order, then structural, analytical-gate and manuscript-number validation; review source-to-output lineage. | Validation failure: inspect affected source and output before using manuscript number. Passing validation is not an independent audit against the publications. | `scripts/validate_data.py` validates 12 files/394 rows; `scripts/validate_decision_gates.py` checks 13 cohorts, 12 eligible AUECs, one exclusion and 35 figure points; `scripts/audit_manuscript_numbers.py` checks displayed claims and the 13-row table. |
| D16 | Submission gate | Check bibliographic details, reporting fit, authorship/disclosures, journal style and release permissions. | Incomplete fields or unlicensed source reproduction: keep manuscript as working draft. | `submission_readiness.md`; publisher PDFs are not in this repository. |

## Reproduction order and boundaries

### Update on 2026-10-21

Figure 2 uses a fixed 6.7-inch canvas and 8.5–9 pt lettering at its Word
insertion size. Explicit text and neutral shading replace hatch coding.
Numerical gates and D01–D16 mapping are unchanged. D10's historical Emax
CSV fields denote maxima of available cohort-summary curves, not fitted
Emax parameters or means/medians of individual maxima. The manuscript now
uses the explicit cohort-mean/cohort-median wording. Primary data and values
are unchanged. Solo olpasiran verification remains pending. Private package
preparation does not close D16 or authorize publication.

### Update on 2026-10-19

D07 retains olpasiran as approximate exploratory quantitative evidence. The
author selected solo repeat verification, not removal of the series or a
request for underlying values. The reading is planned but not completed and
will not constitute independent extraction. The D07 failure path remains
retention of ambiguity and reading-tolerance sensitivity, never invented
marker coordinates. See `olpasiran_author_repeat_protocol.md`.

Figure 2 now explicitly includes the D11 zerlasiran crossing sensitivity and
the D13 shorter-window/area-deletion checks. D14–D16 are condensed into an
interpretation endpoint for evidence appraisal and follow-up study design.
The full D16 submission/rights checks above still apply. The figure is an
evidence-processing workflow, not a clinical dosing algorithm or evidence of
real-world effectiveness. The practical manuscript scenarios are proposed
uses, not newly observed patient data or evaluated implementation outcomes.

The post-review exploratory AUEC check is reproduced by
`scripts/calculate_auec_sensitivity.py` after the common-window calculation.
It evaluates day 15–225, day 15–180 and day 15–197; preserves observations at
or outside the window; deletes eligible interior visits one at a time; and
recalculates boundary interpolation. It permits peak deletion, unlike the
post-peak threshold-deletion diagnostic. All scenarios are retained separately.
See `auec_sensitivity_assessment.md` for interpretation and limitations.

Use the commands in `README.md` from the repository root. The image-extraction
step for the local olpasiran colour check requires the separately supplied
Sohn PDF; the core pixel CSV and derived metrics can be regenerated without
redistributing that PDF. `validate_data.py` checks structure and provenance
columns; `validate_decision_gates.py` independently recalculates selected
analysis gates from the extracted CSVs. Neither proves the underlying source
transcription is correct against the publications.
The optional source-manifest check verifies file identity for all ten
user-supplied PDFs when those files are available in one local directory;
it does not redistribute them or verify the transcribed values.
The separate source-table check verifies active-dose rows on lepodisiran
Supplement 3 eTable 4 and zerlasiran Supplement 3 eTable 2 against locally
obtained PDF text. Visual inspection of the rendered pages is still required
when the PDF layout or extraction changes. Sohn Figure 3 remains a
figure-digitized estimate without an independent second-reader extraction.
Any correction to a transcribed or digitized source row must be logged in
`extraction_audit.md`, followed by recalculation, figure regeneration, table
review, and manuscript-number review.
