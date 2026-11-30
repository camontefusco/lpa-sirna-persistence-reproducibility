# Lp(a) siRNA reproducibility package

This candidate extends the public v1.0.0 numerical release with figure generation,
controlled synthetic validation and source-check code. It is a local release
candidate, not an uploaded release or a replacement for the immutable v1.0.0 archive.

## Reproduction

Use a disposable extracted directory and Python 3.12. Install
`requirements-publication-lock.txt`, then run:

```sh
python scripts/rebuild_publication.py --stage numerical
python scripts/rebuild_publication.py --stage figures
```

The first command regenerates clinical aggregate results, checks all 30 `data/`
files for byte identity, and runs the separate synthetic evaluation and numerical
reference audit. The second generates clinical figures, submission exports and
the synthetic validation figure. Results are written under `outputs/`. No Git
checkout, publisher PDF or source image is needed for these stages.

For Word generation, obtain the official Frontiers Word template separately under
its applicable terms and save it as `templates/frontiers_official_template.docx`.
Then run `python scripts/rebuild_publication.py --stage documents`. The template
is not redistributed. The supplied manuscript text is a dated author-review
snapshot, not an accepted article. Its availability statement describes public
v1.0.0 and explicitly identifies later additions as pending publication.

The tested dependency list records a Python 3.12 macOS ARM64 environment, not a
cross-platform lock or an operating-system installation. Rendering Word documents
additionally needs LibreOffice and Poppler, which pip does not install.

## Sources and validation limits

Original-source verification requires separately obtained publications and images.
`sources_manifest.csv` identifies historical sources. The source-audit report and
extraction scripts describe the later additional olpasiran method, its failed
first attempt and four unresolved readings. Original clinical numerical inputs
were not replaced. No independent human extraction verification was performed.

Synthetic curves are not clinical observations. They test specified calculation
behaviour, not clinical usefulness, participant uncertainty or dosing decisions.
The 726 source-field checks include derived consistency and repeated labels;
they are not 726 independent measurements. Repeated simulation scenarios are
not population error rates. Do not rank products from these means and medians.

## Licences and exclusions

Original code is covered by `LICENSE-CODE` (MIT). Eligible original derived
numerical results are covered by `LICENSE-DATA.md` (CC BY 4.0). These grants do
not relicense publisher content or source-derived values. Attribution and
source limitations remain attached to the aggregate inputs. No new blanket
licence is granted here for manuscript prose or analytical figure artwork.

Publisher PDFs and images, the journal template, session logs, credentials,
Git history, machine-specific paths and street addresses are excluded.
Corresponding-author name, scholarly email and ORCID remain in the scholarly
text. An explicit manifest identifies every included file and checksum. A clean
candidate test does not establish publisher permission or anonymous public access.
