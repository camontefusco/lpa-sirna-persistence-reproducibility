# Step 2 source audit and separate olpasiran method check

## Outcome

The checked tabulated values match their original supplements. The additional
olpasiran method supports 31 of 35 selected points within the existing
heuristic tolerances, with four unresolved by this method. Neither result
establishes independent human extraction accuracy or human repeatability.
The original numerical inputs and manuscript result values were not replaced.
The new findings are recorded here for subsequent manuscript integration;
the frozen step 1 archive and public v1.0.0 release remain unchanged.

## Original-source transcription check

The retained publisher PDFs were read through Poppler `pdftotext -layout`.
Lepodisiran Supplement 3 pages 8-10 and zerlasiran Supplement 3 pages 4-5 were
rendered and visually inspected. The original lepodisiran Figure 3 was also
visually inspected for the seven stored flagged-visit contributor counts.
The two supplement hashes match the historical manifest. Source and image
hashes accompany the machine-readable audit.

| Input | Stored records covered | Checks |
| --- | --- | --- |
| Lepodisiran eTable 4 | 107 dose/visit rows | Median percentage change, BLQ marker and six-person enrolment label; explicit labelled NA cells retained separately |
| Lepodisiran flagged-visit audit | 7 rows | Percentage median/IQR, concentration median/IQR, median absolute change and Figure 3 contributor count |
| Zerlasiran eTable 2 | 20 single-dose rows | Percentage median/IQR, median concentration, baseline, percentage remaining, contributor label/footnote and page |
| Zerlasiran eTable 3 | 27 secondary repeat-dose rows | Percentage median/IQR, baseline, percentage remaining, source group size label and page |

There were zero mismatches among 726 checked stored fields. The count includes
derived percentage-remaining consistency and repeated source group labels;
these are not 726 independent measurements. For lepodisiran, `n=6` is the
enrolment label, not a verified constant visit denominator. The repeat-dose
zerlasiran header labels likewise do not independently establish the number
contributing at every visit. Repeat-dose evidence remains secondary and was
not merged into the single-dose analysis.

The audit does not cover unrecorded lepodisiran IQRs at every visit, every
field in all source tables, participant-level data or all contextual papers.
The fewer-than-three versus fewer-than-four lepodisiran summary-suppression
wording remains unresolved. Source confirmation does not explain fluctuations
in separately calculated group medians.

## Documentation issues and resolutions

The legacy lepodisiran CSV contains `source_page=20`, whereas the verified
locator in the retained PDF is page 10, eTable 4. A printed 20 is not visible
on that supplied page. The source manifest already records page 10. I retained
the frozen CSV bytes and supplied an explicit locator mapping, corrected the
documentation and did not claim that the legacy label is the current PDF page.

An older extraction note described the 304-mg response as strictly greater
than 90% throughout days 29-225. The table reports exactly 90% at day 197.
The note now says at least 90% at the sampled visits and does not assert a
continuous individual response. This correction did not change a stored
measurement or the current manuscript's numerical results.

## Separate olpasiran extraction process

The source was the retained 1667 x 1398 publisher Figure 3 JPEG, from Sohn et
al. (DOI 10.1016/j.clinthera.2022.07.008). Its article PDF is identified by
SHA-256 `209f78b93e38c62fe9dfda3d8890962931cf847f74a6e7ab2bcf29b02a896e40`,
not asserted byte-identical to historical `showPdf.pdf`.

Instead of searching around previous y-coordinates, the extractor scanned
the full plotting height in five-pixel-wide columns at seven visit anchors.
It classified coloured pixels by HSV hue/saturation and estimated candidate
centres from the upper and lower extents of the selected colour component.
The original figure reports symmetric mean/SE error bars, but occlusion and
colour loss can prevent their full recovery. Approximate source-image
calibration used y=213 at zero change and y=965 at -100% change. The reading
scripts do not load the primary coordinate CSV.

Version 1 joined colour interruptions of at most four pixels. Its selected
components sometimes represented only one error-bar fragment. It was locked
and retained, not discarded or described as a successful complete extraction.
Version 2 allowed interruptions of up to 40 pixels after inspection of source
colour profiles. This was an exploratory source-guided revision before any
quantitative comparison against the primary coordinate file, not a prospectively
validated extraction algorithm. A component can still include a connecting
line or lose part of an occluded bar.

Both versions were saved with reading hashes before comparison. The v2 reading
SHA-256 is `85f31d56c370d21bbb77c6821acd724f36afaea22a9b95aaabcb672d7283767e`;
the preserved v1 reading SHA-256 is
`009dae549ce9244834b2eab9bb1e505db07410dcc0b80f31a9e1984bde216e4e`.
The locks record software versions, calibration, source-image identity,
script hashes and prior exposure. The operator had seen the figure and
earlier results in prior project work; this is explicitly nonblinded and
AI-assisted. No new human author-repeat file or independent-reader record
was created or implied.

## Comparison results

Of 35 planned readings, 31 were accepted as approximate method-check points.
Their maximum absolute difference from the retained coordinate readings was
1.3354 percentage points. None exceeded its primary 3- or 5-point heuristic
tolerance. This is descriptive agreement, not statistical validation of those
tolerances or proof of accurate original measurements.

| Cohort and day | Status of the additional method | Handling |
| --- | --- | --- |
| 75 mg Japanese, day 57 | Overlapping marker region | Candidate retained, not accepted as a separate mean |
| 75 mg non-Japanese, day 57 | Overlapping marker region | Candidate retained, not accepted as a separate mean |
| 75 mg Japanese, day 113 | Insufficient colour support | Not quantitatively compared |
| 225 mg Japanese, day 15 | Occluded marker/error-bar evidence | Candidate retained but not accepted |

The first two reflect the known unresolved overlap. The latter two are
limitations of this additional automated method; they do not establish that
the original manual source reading is wrong or that all methods must fail.
No ambiguous candidate was substituted into the primary input or silently
interpolated into the additional curve.

Complete separate day 15-225 averages were therefore calculated only for the
3- and 9-mg cohorts. They were 35.6848% and 63.3954%, respectively, versus
35.8167% and 63.6955% from the retained full-precision coordinates. Differences
were -0.1319 and -0.3001 percentage points. No full-window additional average
was calculated for either 75-mg cohort or the 225-mg cohort because their
separate readings were incomplete. The primary high-dose averages are not
independently verified by this check and remain exploratory as before.

## Reproduction and retained files

From the local project root, after obtaining the sources separately:

```sh
python scripts/audit_source_fields_step2.py SOURCE_DIRECTORY --out outputs/source_audit_2026-11-30/tables
python scripts/extract_olpasiran_cap_midpoints.py FIGURE3_LARGE_JPEG --out NEW_V1_DIRECTORY
python scripts/extract_olpasiran_cap_midpoints_v2.py FIGURE3_LARGE_JPEG --out NEW_V2_DIRECTORY
python scripts/compare_olpasiran_cap_check.py NEW_V2_DIRECTORY
```

Use a new directory for a repeated extraction. Existing locked readings are
not overwritten. The extraction requires NumPy 1.26.4 and Pillow 10.4.0 in
the exercised environment; table checking additionally requires Poppler.
Both the stored-coordinate and additional-reading hashes are recorded at
comparison. The table audit records PDF hashes and the contributor-count
image hash. Original publisher files are excluded from the private audit
package and are not redistributed.

All 30 numerical data files remain byte-identical to the frozen step 1
snapshot. All 59 current unit tests pass. This step supports the statement
that specified source fields and a partial additional extraction method were
checked. It does not support claiming fully established extraction accuracy,
complete high-dose curve repeatability, independent human verification or
clinical usefulness. Controlled synthetic validation is a separate step.
