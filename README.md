# ReeWii Open Data — US Furniture Dimension and Clearance Datasets

Version 2.2.0 | 2026-12-16 | CC BY 4.0

## What this is

24 machine-readable tables (275 rows) covering furniture dimensions and the clearance each piece needs in use, for US residential interiors. Units are inches.

Most furniture specifications describe the closed dimension: a 60 inch dresser is 60 inches until the drawer is pulled out and it becomes 78. This dataset carries both the closed dimension and the in-use dimension, plus the clearance required on each side for circulation, opening, and access.

## Files

`sizing/` contains 24 CSV files, one per category:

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

- Concept DOI: 10.5281/zenodo.25243603
- This version: 10.5281/zenodo.25290889 (v2.2.0)

Cite as:

> ReeWii Open Data (2026). Furniture dimension and clearance datasets for US homes, v2.2.0. Zenodo. DOI 10.5281/zenodo.25290889.

## Links

- Dataset hub: https://reewii.com/pages/open-data
- Website: https://reewii.com
- Source repository: https://github.com/REEWII-hub/reewii-open-data
- Hugging Face: https://huggingface.co/datasets/reewii/reewii-open-data
- Kaggle: https://www.kaggle.com/datasets/reewiishop/reewii-open-data

Corrections are versioned. Open an issue in the repository or use the contact page.
