# Source audit on 29 November 2026

The two quantitative Supplement 3 PDFs and the replacement Sohn article are
available in the ignored local `sources_private` directory. They are not
included in the numerical or publication rebuild archive.

## Tabulated inputs

`python scripts/audit_source_tables.py sources_private` passed on 29 November:
107 lepodisiran median/BLQ-marker cells and 20 zerlasiran visit-dose rows matched
the stored CSVs. The latter check covers median concentrations, percentage
changes and percentage-change IQRs, not every source-table field. Lepodisiran
IQRs and participant-level values are not covered by that parser.

The lepodisiran Supplement 3 SHA-256 is
`1c86665781b9f93f40e22ad8697d4e1934ed1828d396feb35c49c057a2945008`;
zerlasiran is
`078023076f434ca27c4954bef4cdffcd06369264202a6e7a4ed519ec522698f7`.
Both match the historical source manifest. Rendered page 10/eTable 4 and
page 4/eTable 2 were inspected. Missing visits and BLQ footnotes remain explicit;
the zerlasiran footnote confirms 5/6/3 contributors after day 150 for 300 mg,
600 mg and placebo. No numerical input correction was indicated by these checks.

## Olpasiran identity and limits

The available article is `1-s2.0-S0149291822002399-main.pdf`, SHA-256
`209f78b93e38c62fe9dfda3d8890962931cf847f74a6e7ab2bcf29b02a896e40`.
This is not byte-identical to historical `showPdf.pdf`; the original manifest
was not overwritten. Its rendered PDF page 7 carries Sohn et al., journal
page 1243, September 2022, and Figure 3 labelled mean (SE) percentage change.
The plotted dose/population labels agree with the five stored series. This
supports replacement-source identity, not proof of historical file identity
or exact values for the 35 digitized points.

The crowded early visits and overlapping day-57 high-dose markers remain
ambiguous. No independent human extraction or author-repeat reading was
performed. The existing figure-reading tolerance remains exploratory.

## Unresolved issues

The lepodisiran fewer-than-three versus fewer-than-four contributor suppression
wording remains unresolved. Aggregate medians do not identify the participants
determining each visit's value, and checking source transcription does not
explain biological fluctuations. The current source audit covers the three
primary quantitative sources, not all contextual publications or every field
in the source reports. It is AI-assisted source checking, not an independent
scientific or clinical validation.
