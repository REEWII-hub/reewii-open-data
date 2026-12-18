---
license: cc-by-4.0
language:
- en
pretty_name: ReeWii Open Data - Furniture Sizing and Clearance Reference
size_categories:
- n<1K
tags:
- interior-design
- furniture
- home-improvement
- spatial-planning
- reference-data
- measurements
- accessibility
source_datasets:
- original
---

# ReeWii Open Data - Furniture Sizing and Clearance Reference

**ReeWii Open Data is a collection of 24 machine-readable reference tables covering furniture dimensions, room clearances, and spatial planning rules for residential interiors.** It contains 275 rows and 422 columns in total, published as plain CSV under CC BY 4.0. Every numeric value is tied to a named source: a section of US accessibility code, a federal regulation, a published standard, or a documented ReeWii editorial rule.

The purpose is narrow and practical. When someone asks how much space is needed behind a dining chair, how high a pendant should hang over a table, or what walkway width a bedroom needs, the answer should be a number with a citation rather than a guess. This dataset exists so those numbers are quotable, diffable, and reusable in software.

## What is inside

Each file is one topic and each row is one rule. Units are US customary, with metric given in a separate column on every table.

| File | Rows | Columns |
|---|---|---|
| `furniture-clearances` | 23 | 12 |
| `bedroom-circulation` | 15 | 19 |
| `closet-aisle` | 15 | 15 |
| `rug-size-room` | 14 | 19 |
| `dining-chair-pullout` | 14 | 13 |
| `bar-stool-height` | 13 | 16 |
| `crib-clearance` | 13 | 19 |
| `laundry-clearance` | 13 | 21 |
| `dining-table-room` | 12 | 19 |
| `wardrobe-closet-depth` | 12 | 20 |
| `doorway-stair-clearance` | 12 | 22 |
| `sofa-seat-room` | 10 | 21 |
| `coffee-table-room` | 10 | 17 |
| `kitchen-island-aisle` | 10 | 16 |
| `bookshelf-depth` | 10 | 16 |
| `bathroom-vanity-clearance` | 10 | 20 |
| `wall-art-height` | 10 | 17 |
| `mattress-sizes` | 9 | 21 |
| `curtain-rod-length` | 9 | 17 |
| `nightstand-height` | 9 | 16 |
| `tv-viewing-distance` | 8 | 19 |
| `desk-chair-clearance` | 8 | 16 |
| `dresser-clearance` | 8 | 17 |
| `sideboard-depth` | 8 | 14 |

## Column schema

Every table starts with `id` and shares this core:

| Column | Meaning |
|---|---|
| `id` | Stable row identifier, safe to join against |
| `item` | The furniture piece or space being measured |
| `dimension_type` | What the number describes, for example clearance or walkway |
| `unit` | Unit of the primary value |
| `min_value`, `recommended_value`, `max_value` | Numeric bounds, where applicable |
| `constraint_condition` | The situation the rule applies to |
| `source_type` | One of `ada_code`, `regulation`, `published_standard`, `industry_standard`, `reewii_constant` |
| `source_ref` | Section, part, or standard clause |
| `source_url` | Link to the primary source |
| `last_verified` | Date the value was last checked against its source |

The `source_type` column is the part that matters most for downstream use. It separates legally binding requirements from editorial judgment, so a consumer of the data can filter to code-backed rows only, or keep the practical ranges alongside them.

## How to use it

Load a single table without downloading the repository:

```python
import pandas as pd

url = "https://huggingface.co/datasets/reewii/open-data/resolve/main/data/sofa-seat-room.csv"
df = pd.read_csv(url)
```

Filter to code-backed rows only:

```python
code_rows = df[df["source_type"] == "ada_code"]
```

A typed reader is also published, with identical table names, on npm and PyPI as `reewii-open-data`.

## Sources and verification

Rows derive from the 2010 ADA Standards for Accessible Design, US federal regulations including 24 CFR and 28 CFR parts, published industry standards, and ReeWii's own measurement work. Source references are quoted at section level rather than cited generically, and each row carries the date it was last verified. Corrections are welcome as issues on the repository.

## License

Data is released under Creative Commons Attribution 4.0 International. Code in the companion packages is MIT. Attribution should name ReeWii and link to this dataset page.

## Citation

```
ReeWii. (2026). ReeWii Open Data - Furniture Sizing and Clearance Reference (v2.2.0)
[Data set]. Zenodo. https://doi.org/10.5281/zenodo.25290889
```

Archived copies with permanent identifiers:

- Zenodo concept DOI: `10.5281/zenodo.25243603`
- Harvard Dataverse: `10.7910/DVN/QESCI5`
- GitHub: `https://github.com/REEWII-hub/reewii-open-data`
- Canonical site: `https://reewii.com/pages/open-data`

## Maintainer

Published by ReeWii, an interiors and home furnishing studio. Questions and correction requests go through the repository issue tracker.
