# Olpasiran original figure visual recheck

## Outcome

Fresh approximate readings of all 35 selected Figure 3 points agree with the stored extraction within its existing 3/5-percentage-point reading tolerances. No primary inputs were replaced. This is an AI-assisted, nonblinded recheck with prior exposure to the stored readings, not independent human extraction, formal within-reader repeatability or a completed author-repeat JSON comparison.

The user supplied the original article and publisher large Figure 3 JPEG. The full PDF page 7 (printed page 1243) and full JPEG were visually inspected. Figure 3 reports mean (SE) percentage change, with cohort labels n=6,6,5,6,4, not visit-specific counts. PDF text reports approximately 95% day-57 reduction for both 75-mg groups, consistent with the overlapping markers; it does not resolve their exact pixel centres. The early above-baseline points are visible source summaries, not project fabrication, but are outside the selected day 15–225 extraction window. No cause is established for those early changes.

## Recheck coordinates and calibration

JPEG dimensions are 1667 by 1398 pixels. Approximate tick centres are y=213 for zero change and y=964 for -100% change, with y increasing downwards. Positive reduction is (y-213)*100/751. Selected days are 15,29,57,85,113,155,225; approximate x positions are 330,414,580,744,909,1157,1569. Coordinates are manual visual estimates, not automated marker detection or exact tabulated observations. At the two day-57 75-mg points, y=925 represents the shared visible overlap region, not a separately resolved marker for either group.

| Cohort | Approximate y coordinates in day order | Maximum absolute point difference from stored rounded change in percentage points | Recheck day 15–225 average reduction |
|---|---|---|---|
| 3 mg Japanese | 498,632,634,531,469,408,360 | 0.244 | 35.832% |
| 9 mg Japanese | 664,797,814,777,721,638,510 | 0.609 | 63.418% |
| 75 mg Japanese | 809,886,925,909,905,856,724 | 0.556 | 86.134% |
| 75 mg non-Japanese | 844,914,925,916,907,875,770 | 0.749 | 88.526% |
| 225 mg Japanese | 858,931,958,959,947,935,889 | 1.215 | 95.823% |

Trapezoidal integration of these recheck readings gives a largest difference of about 0.53 percentage points in the time average relative to the retained full-precision pixel-derived results. Agreement supports retaining approximate exploratory values, not validating the heuristic tolerances statistically. The 225-mg day-225 reading is about 90%; classification relative to an exact 90% threshold remains uncertain. Small visible rises and plateaus should not be interpreted as precise biological constancy or renewed drug activity.

## Source identity and remaining limitations

The supplied PDF SHA-256 is `209f78b93e38c62fe9dfda3d8890962931cf847f74a6e7ab2bcf29b02a896e40`. It differs from the historical `showPdf.pdf` checksum. Article identity, Figure 3, caption, dose labels and plotted trajectories match the intended Sohn article (DOI 10.1016/j.clinthera.2022.07.008); byte identity with the unavailable old PDF is not claimed. The historical manifest was not overwritten. Both new source files are preserved only in ignored local `sources_private/` and excluded from curated packages.

This resolves the missing-original-figure access problem for further review. It does not establish agreement with the user's own reading, for which no recorded numerical extraction has been supplied. Manuscript and package statements about original-source availability and AI rechecking need a subsequent versioned update; author-review Word/PDF files and the existing private ZIP were not regenerated during this audit.
