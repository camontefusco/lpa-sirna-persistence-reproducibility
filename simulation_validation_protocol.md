# Controlled workflow validation protocol

Protocol established locally on 29 November 2026 before the simulation runner
was implemented or its outputs generated. This is a dated, internally
prespecified validation exercise, not a registered or externally preregistered
study. The runner records this file's SHA-256. Any later change requires an
explicit amendment and a new protocol hash.

## Question

For synthetic reduction curves with known continuous responses, how do sparse
visits, follow-up coverage and integer rounding affect downward-crossing
estimates and time-averaged lowering? Does the existing coverage rule withhold
averages when the requested interval is unsupported?

## Fixed design

All values are simulated percentage reductions, not participants, drugs,
clinical observations or fitted clinical models. Six curves cover linear
recovery, exponential recovery with post-peak half-times of 90 and 240 days,
a plateau followed by exponential recovery, a sub-90-percent peak, and a
nonmonotonic curve containing a brief dip. All begin at zero reduction on day
0 and rise linearly to their peak on day 30. The normal peak is 95 percent;
the low peak is 70 percent. The plateau ends on day 240 with subsequent
half-time 120 days. Linear recovery is 0.3 percentage points per day after
day 30, bounded below at zero. The low-peak curve has half-time 90 days.
The nonmonotonic vertices after day 30 are (130,70), (142,45), (154,70),
(250,30), (365,10), with linear interpolation between vertices.

Four schedules are fixed: every 7, 30 or 60 days from day 0, plus a source-like
irregular schedule at days 0, 7, 14, 30, 60, 90, 150, 210, 270, 330 and 365.
Append day 365 to the regular schedules. Three coverage settings retain the
full series, truncate at day 197 (adding that final measurement), or start at
day 29 (adding that initial measurement). Sampling a coverage boundary is a
synthetic design choice, not an imputed observation in a real source.

Two reporting settings use exact values or nearest-integer rounding
(`floor(value + 0.5)` for nonnegative values). This gives 144 fixed scenarios.
No random sampling, seed, parameter search or selection of favourable
scenarios is used. Thresholds are 50, 80 and 90 percent; averaging windows
are days 15 to 225 and 15 to 365. All scenarios must be retained.

## Methods and outputs

Use the existing `average()` and `threshold_result()` functions in
`scripts/explore_recovery_robustness.py`. Compare their output with independently
specified continuous-curve truth: exact integration/formulas for exponential
segments and exact piecewise-linear integration for linear segments.
Report signed and absolute average error in percentage points; signed and
absolute last downward-crossing error in days; observed bracket width and
whether it contains the true crossing; discrepancies between observed and
true attainment/crossing status; and the number of downward crossings hidden
by sampling. Preserve statuses for thresholds not observed as reached and
crossings unobserved at the final visit. These refer to observation, not proof
that a continuous curve never reached or crossed a threshold.

Report all 432 threshold evaluations and 288 averaging-window evaluations,
with summaries by schedule and reporting precision. Counts and proportions
describe this fixed design, not probabilities in clinical populations.

## Checks specified before execution

The exact piecewise-linear curve sampled at all its vertices must reproduce
analytic area and last crossing to numerical tolerance (1e-9). Every unsupported
averaging interval must return no estimate. For an unrounded monotonic curve
with an observed crossing, its observed bracket must contain the known
crossing (1e-9 tolerance). These are software checks, not clinical acceptance
criteria. Do not require rounded or nonmonotonic sparse curves to satisfy the
same containment property; any failures are findings to report. No universal
clinical error tolerance or performance superiority will be inferred.

## Limits

The design does not simulate patient variability, attrition mechanisms, assay
BLQ imputation, reader disagreement or realistic measurement-error
distributions. It does not establish independent extraction accuracy,
biological parameter validity, improved trial design, clinical utility or
performance beyond these specified curves and schedules. It cannot validate
the heuristic olpasiran reading tolerance statistically.
