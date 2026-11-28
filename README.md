# Lp(a) siRNA aggregate response analysis

This curated computational package contains original analysis code, published aggregate factual inputs with source attribution, and derived numerical results for selected olpasiran, lepodisiran and zerlasiran cohorts. It is not a patient-level dataset, clinical dosing tool, product ranking or independent verification of figure extraction. Olpasiran means are approximate; other source curves are medians and are not on a common inferential scale.

Original code is MIT licensed (`LICENSE-CODE`). Eligible original derived results are CC BY 4.0 (`LICENSE-DATA.md`), with explicit third-party exclusions. Source DOIs and extraction locations are recorded in `sources_manifest.csv`; retain those citations. No publisher PDFs/images, private logs, residential addresses, manuscript drafts, official templates or Git history are distributed in this computational package.

## Reproduce the numerical results

Use Python 3.12 or later. Core numerical scripts use the standard library. In a disposable extracted copy, run each script named in `scripts/run_reproducibility_check.py` under `CALCULATE`, in the listed order, from the package root. Those calculations overwrite derived CSV/JSON files. Compare the regenerated `data/` file hashes with `PUBLIC_MANIFEST.json` using SHA-256. Do not use the Git-dependent wrapper on an uncommitted extracted ZIP. Optional plotting requires `requirements-figures.txt`; Word/template generation and source-PDF audits are outside this package.

The package contains the original Git-dependent runner as a procedural reference, not a claim that all its editorial/PDF checks are present. The release check reported alongside the archive covers numerical regeneration and byte comparison only. Model provenance is described in `ai_provenance.md`; AI-assisted checks are not independent human extraction.

## Version and access

The inventory identifies the exact included bytes and the older source-basis commit. This is a curated working-file snapshot, not an assertion that all files belong to that commit. A local candidate is not public access. A verified public URL and immutable release identifier must be supplied after publication succeeds. No DOI has been minted.
