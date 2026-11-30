# Data dictionary

30 November 2026 source-location clarification: `source_page=20` in the legacy
lepodisiran extraction must not be interpreted as page 20 of the currently
retained Supplement 3 PDF. The verified locator is PDF page 10, eTable 4,
as recorded in `sources_manifest.csv`. A printed page 20 is not visible on
that supplied page. The historical CSV bytes are preserved; the mapping is
recorded in the step 2 source audit. This is a provenance-label clarification,
not a correction to any response measurement.

23 October 2026 source audit: `lepodisiran_flagged_visit_audit.csv` contains seven manually verified dose/visit summaries from original Supplement 3 eTables 2-4 and Figure 3. `n_enrolled` is enrollment; `n_observed_figure3` is the published visit-specific observation count, not a precision weight or proof of a fixed participant panel. IQR columns describe participant spread, not confidence intervals. Median absolute changes and concentration medians are separate marginal summaries. This supplementary audit does not replace or alter the original extraction CSV.

Reevaluation on 22 October 2026: `n` in `lepodisiran_etable4_single_dose.csv` is the legacy dose-group enrollment label (6), not verified visit-specific contributor counts. Follow-up could stop according to individual response; do not use this field as a constant denominator, precision weight or fixed-panel guarantee. The original values are preserved, with this scope correction. `recovery_reevaluation.json` records post-hoc threshold-grid and interpolation/window diagnostics plus input hashes; its values are derived scenarios, not observations or confidence bounds.

- `percent_remaining`: 100 + reported percent change from baseline.
- `placebo_adjusted`: whether the reported change is placebo-adjusted.
- `mean_or_median`: preserve the publication's summary statistic.
- `digitized`: `yes` only when values are recovered from a plotted figure.
- `digitization_uncertainty`: qualitative or quantitative estimate recorded for every digitized value.
- `quality_grade`: High, Moderate, or Low based on table availability, sample size, follow-up, and assay clarity.
- `pd_censoring_summary.csv`: one row per primary single-dose cohort and 50%, 80%, or 90% reduction threshold. `last_observed_at_or_above_day` is an observed visit, not an interpolated duration. `estimated_descending_crossing_day` is a descriptive table-curve crossing; it can equal the observed visit when the visit itself is exactly at threshold. It is blank for figure-digitized olpasiran. `status` distinguishes not reached, observed-visit crossing, interpolated crossing, right-censoring, and figure-reading uncertainty. This CSV is generated from the current product metric files; it does not contain patient-level estimates.
- `zerlasiran_threshold_sensitivity.csv`: for each 300/600 mg median curve and 50/80/90% threshold, the two observed visits bracketing the last downward crossing, their reductions, the linear crossing, and the range from deleting one interior post-peak visit at a time. These ranges probe sparse-visit dependence; they are not confidence intervals or individual durations.
