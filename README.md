# ReeWii Open Data — US Furniture Dimension and Clearance Datasets

**DOI — cite this: [10.5281/zenodo.25243603](https://doi.org/10.5281/zenodo.25243603)** · data v2.5.0 · 28 tables, 331 rows · CC BY 4.0 · last verified 2026-12-16

> **Cite as:** ReeWii. (2026). *ReeWii Open Data: 28 US furniture sizing and clearance datasets* (v2.5.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25243603
>
> That concept DOI always resolves to the newest release. Version-specific DOI for v2.5.0: 10.5281/zenodo.25672388 (v2.2.0, 24 tables: 10.5281/zenodo.25290889 — superseded). Do not cite 10.5281/zenodo.25243604 (16 tables, v2.0.0) or figshare 10.6084/m9.figshare.35336998 — both are superseded snapshots. BibTeX, APA, MLA, Chicago: https://reewii.com/pages/cite-reewii-open-data

## What this is

28 machine-readable tables (331 rows) covering furniture dimensions and the clearance each piece needs in use, for US residential interiors. Units are inches.

Most furniture specifications describe the closed dimension: a 60 inch dresser is 60 inches until the drawer is pulled out and it becomes 78. This dataset carries both the closed dimension and the in-use dimension, plus the clearance required on each side for circulation, opening, and access.

## Files

`data/` contains 28 CSV files, one per category:

bar-stool-height, bathroom-vanity-clearance, bedroom-circulation, bookshelf-depth, chair-pullout, closet-aisle, closet-depth-sizes, coffee-table-sizes, crib-clearance, curtain-rod-length, desk-chair-clearance, dining-table-sizes, doorway-stair-clearance, dresser-clearance, furniture-clearance-dimensions, kitchen-island-aisle-width, laundry-clearance, mattress-sizes, nightstand-height, rug-sizes, sideboard-depth, sofa-sizes, tv-size-viewing-distance, wall-art-hanging-height

Each file has a header row. Row identifiers are stable across versions.

## Source types

Every row records which kind of source the number comes from:

- `ada_code` — quoted from the ADA Standards for Accessible Design
- `regulation` — US federal regulation
- `published_standard` — a published industry standard
- `industry_standard` — a named industry guideline
- `reewii_constant` — a labelled editorial constant from ReeWii

The two are never mixed silently: rows that are legal requirements apply to covered buildings, editorial rows are planning guidance for ordinary homes.

## Coverage and limits

US residential interiors only, inches only, no metric conversion. Not a compliance checklist for a specific building. Intended for layout planning, product sizing, and software that needs real clearance numbers.

## Versions and citation

- Release **v2.5.0** — 28 tables, 331 rows (sectional sofa depth, bunk bed clearance and outdoor cover size added, deposited on Zenodo)
- Release **v2.5.0** — 28 tables, 331 rows (lighting placement table added, deposited on Zenodo)
- Data release **v2.5.0** — the numbers above, last verified 2026-12-20
- Concept DOI (always newest): 10.5281/zenodo.25243603
- Version DOI for v2.5.0: 10.5281/zenodo.25672388
- Superseded, do not cite: 10.5281/zenodo.25243604 (v2.0.0, 16 tables), figshare 10.6084/m9.figshare.35336998 (16-table snapshot)

Cite as:

> ReeWii. (2026). ReeWii Open Data: 24 US furniture sizing and clearance datasets (v2.2.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25243603

Release-by-release history, including the 4-table v1.0.0 first cut: https://reewii.com/pages/open-data-changelog

## Decision pages

Two pages built directly from these tables, each answering one question instead of listing everything:

- **Apartment furniture clearance chart** — what actually fits in a studio, a 1-bed and a 2-bed. Worked from the clearance rows: a 10×10 ft room takes a full mattress with 18 in spare (R15) but not a king, which needs 124 in against 120 in available (R13). https://reewii.com/pages/apartment-furniture-clearance-chart
- **ADA vs design guideline clearance** — where the mandatory minimum and the design convention differ, row by row. Widest gap: table edge to wall 42 in under the guideline read of P05 vs 60 in in P09 (18 in apart). Sharpest conflict: a 36 in counter surface sits 2 in above the ADA 902.3 limit of 34 in (B01 vs C06). https://reewii.com/pages/ada-vs-design-guideline-clearance

## Links

- Dataset hub: https://reewii.com/pages/open-data
- Website: https://reewii.com
- Source repository: https://github.com/REEWII-hub/reewii-open-data
- Hugging Face: https://huggingface.co/datasets/reewii/reewii-open-data
- Kaggle: https://www.kaggle.com/datasets/reewiishop/reewii-open-data

Corrections are versioned. Open an issue in the repository or use the contact page.
