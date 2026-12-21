---
license: cc-by-4.0
language:
  - en
pretty_name: ReeWii Open Data - furniture sizing and clearance
version: 2.2.0
size_categories:
  - n<1K
task_categories:
  - table-question-answering
tags:
  - furniture
  - interior-design
  - space-planning
  - dimensions
  - clearance
  - tabular
  - csv
configs:
  - config_name: furniture-clearances
    data_files: data/furniture-clearances.csv
  - config_name: mattress-sizes
    data_files: data/mattress-sizes.csv
  - config_name: sofa-seat-room
    data_files: data/sofa-seat-room.csv
  - config_name: dining-table-room
    data_files: data/dining-table-room.csv
  - config_name: wardrobe-closet-depth
    data_files: data/wardrobe-closet-depth.csv
  - config_name: rug-size-room
    data_files: data/rug-size-room.csv
  - config_name: coffee-table-room
    data_files: data/coffee-table-room.csv
  - config_name: tv-viewing-distance
    data_files: data/tv-viewing-distance.csv
  - config_name: kitchen-island-aisle
    data_files: data/kitchen-island-aisle.csv
  - config_name: desk-chair-clearance
    data_files: data/desk-chair-clearance.csv
  - config_name: bookshelf-depth
    data_files: data/bookshelf-depth.csv
  - config_name: curtain-rod-length
    data_files: data/curtain-rod-length.csv
  - config_name: dresser-clearance
    data_files: data/dresser-clearance.csv
  - config_name: nightstand-height
    data_files: data/nightstand-height.csv
  - config_name: sideboard-depth
    data_files: data/sideboard-depth.csv
  - config_name: wall-art-height
    data_files: data/wall-art-height.csv
  - config_name: doorway-stair-clearance
    data_files: data/doorway-stair-clearance.csv
  - config_name: bar-stool-height
    data_files: data/bar-stool-height.csv
  - config_name: bedroom-circulation
    data_files: data/bedroom-circulation.csv
  - config_name: bathroom-vanity-clearance
    data_files: data/bathroom-vanity-clearance.csv
  - config_name: crib-clearance
    data_files: data/crib-clearance.csv
  - config_name: dining-chair-pullout
    data_files: data/dining-chair-pullout.csv
  - config_name: laundry-clearance
    data_files: data/laundry-clearance.csv
  - config_name: closet-aisle
    data_files: data/closet-aisle.csv
---

# ReeWii Open Data — 24 US furniture sizing and clearance datasets

![ReeWii Open Data](assets/reewii-cover-1128x568.jpg)

275 rows across 24 tables, for the two questions a room plan has to answer: how big is the piece, and how much floor does it cost once somebody uses it.

Each row carries a stable id (`F07`, `K03`, `A08`), the inputs it was computed from, the result, and a named clearance standard. Inputs and results sit in separate columns, so the arithmetic can be re-run instead of copied.

**DOI — cite this: [10.5281/zenodo.25243603](https://doi.org/10.5281/zenodo.25243603)** · data v2.2.0 (catalogue release v2.3.0) · 24 tables, 275 rows · CC BY 4.0 · last verified 2026-12-16

> **Cite as:** ReeWii. (2026). *ReeWii Open Data: 24 US furniture sizing and clearance datasets* (v2.2.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25243603
>
> That concept DOI always resolves to the newest release. Version-specific DOI for this data: 10.5281/zenodo.25290889. Do not cite 10.5281/zenodo.25243604 (16 tables, v2.0.0) — superseded snapshot. BibTeX, APA, MLA, Chicago: <https://reewii.com/pages/cite-reewii-open-data>

## Tables

| # | Dataset | Rows | File |
| --- | --- | --- | --- |
| 1 | Furniture Clearance & Dimension | 23 | `data/furniture-clearances.csv` |
| 2 | Mattress Size & Room Fit | 9 | `data/mattress-sizes.csv` |
| 3 | Sofa Seat & Room Fit | 10 | `data/sofa-seat-room.csv` |
| 4 | Dining Table Seat & Room Fit | 12 | `data/dining-table-room.csv` |
| 5 | Wardrobe & Closet Depth | 12 | `data/wardrobe-closet-depth.csv` |
| 6 | Rug Size & Room Fit | 14 | `data/rug-size-room.csv` |
| 7 | Coffee Table Size & Room Fit | 10 | `data/coffee-table-room.csv` |
| 8 | TV Size & Viewing Distance | 8 | `data/tv-viewing-distance.csv` |
| 9 | Kitchen Island Aisle | 10 | `data/kitchen-island-aisle.csv` |
| 10 | Desk & Chair Clearance | 8 | `data/desk-chair-clearance.csv` |
| 11 | Bookshelf Depth | 10 | `data/bookshelf-depth.csv` |
| 12 | Curtain Rod & Panel | 9 | `data/curtain-rod-length.csv` |
| 13 | Dresser Clearance | 8 | `data/dresser-clearance.csv` |
| 14 | Nightstand Height | 9 | `data/nightstand-height.csv` |
| 15 | Sideboard Depth | 8 | `data/sideboard-depth.csv` |
| 16 | Wall Art Hanging Height | 10 | `data/wall-art-height.csv` |
| 17 | Doorway, Stair & Corridor Clearance | 12 | `data/doorway-stair-clearance.csv` |
| 18 | Bar Stool & Counter Height | 13 | `data/bar-stool-height.csv` |
| 19 | Bedroom Circulation & Aisle | 15 | `data/bedroom-circulation.csv` |
| 20 | Bathroom Vanity Clearance | 10 | `data/bathroom-vanity-clearance.csv` |
| 21 | Crib Placement and Clearance | 13 | `data/crib-clearance.csv` |
| 22 | Dining Chair Pull-Out | 14 | `data/dining-chair-pullout.csv` |
| 23 | Laundry Appliance Clearance | 13 | `data/laundry-clearance.csv` |
| 24 | Closet Aisle Width | 15 | `data/closet-aisle.csv` |

## Each table has its own page

The CSV is the data; the page is the explainer, with the field dictionary, a worked example and the source behind every row. Cite the page when you need the reasoning, the CSV when you need the numbers.

| Dataset | Page |
| --- | --- |
| Furniture Clearance & Dimension | <https://reewii.com/pages/furniture-clearance-dimensions> |
| Mattress Size & Room Fit | <https://reewii.com/pages/mattress-sizes> |
| Sofa Seat & Room Fit | <https://reewii.com/pages/sofa-sizes> |
| Dining Table Seat & Room Fit | <https://reewii.com/pages/dining-table-sizes> |
| Wardrobe & Closet Depth | <https://reewii.com/pages/closet-depth-sizes> |
| Rug Size & Room Fit | <https://reewii.com/pages/rug-sizes> |
| Coffee Table Size & Room Fit | <https://reewii.com/pages/coffee-table-sizes> |
| TV Size & Viewing Distance | <https://reewii.com/pages/tv-size-viewing-distance> |
| Kitchen Island Aisle | <https://reewii.com/pages/kitchen-island-aisle-width> |
| Desk & Chair Clearance | <https://reewii.com/pages/desk-chair-clearance> |
| Bookshelf Depth | <https://reewii.com/pages/bookshelf-depth-sizes> |
| Curtain Rod & Panel | <https://reewii.com/pages/curtain-rod-length> |
| Dresser Clearance | <https://reewii.com/pages/dresser-clearance> |
| Nightstand Height | <https://reewii.com/pages/nightstand-height> |
| Sideboard Depth | <https://reewii.com/pages/sideboard-depth> |
| Wall Art Hanging Height | <https://reewii.com/pages/wall-art-hanging-height> |
| Doorway, Stair & Corridor Clearance | <https://reewii.com/pages/doorway-stair-clearance> |
| Bar Stool & Counter Height | <https://reewii.com/pages/bar-stool-height> |
| Bedroom Circulation & Aisle | <https://reewii.com/pages/bedroom-circulation> |
| Bathroom Vanity Clearance | <https://reewii.com/pages/bathroom-vanity-clearance> |
| Crib Placement and Clearance | <https://reewii.com/pages/crib-clearance> |
| Dining Chair Pull-Out | <https://reewii.com/pages/dining-chair-pullout> |
| Laundry Appliance Clearance | <https://reewii.com/pages/laundry-clearance> |
| Closet Aisle Width | <https://reewii.com/pages/closet-aisle> |

## How rows are sourced

Every row is tagged, and the tag is part of the data rather than a footnote:

- `published_standard`, `industry_standard`, `published_guidance` — figures from published planning guidance such as NKBA kitchen aisles, ergonomic desk depth, or gallery hanging height.
- `code` — US accessibility code (ADA 2010 Standards 403.5.1, 304.3, 305.3) or a US federal regulation (Fair Housing Act 24 CFR 100.205).
- `reewii_standard` — constants we added and label as ours, such as six inches of hand clearance in front of an open drawer.

`SOURCES.md` lists the link behind each file; `datasets.json` carries the per-file metadata and row count.

## Usage

```python
import pandas as pd

df = pd.read_csv("hf://datasets/reewii/reewii-open-data/data/kitchen-island-aisle.csv")
df[["id", "scenario", "room_span_in", "source_type"]].head()
```

Typical questions these tables answer directly:

- "How much wall does a 60-inch dresser need?" — `dresser-clearance`, row `S03`.
- "What aisle do I need around a kitchen island that seats three?" — `kitchen-island-aisle`, row `Q07`.
- "How wide should curtain panels be for a 60-inch window?" — `curtain-rod-length`, row `R04`.

## Licence and citation

Data files are CC BY 4.0. Row ids are stable; what moves is the verification date.

Cite with the concept DOI, which always resolves to the newest release:

```
ReeWii. (2026). ReeWii Open Data: 24 US furniture sizing and clearance datasets (v2.2.0)
[Data set]. Zenodo. https://doi.org/10.5281/zenodo.25243603
```

Version-specific DOI for this data (v2.2.0): `10.5281/zenodo.25290889`. Do not cite `10.5281/zenodo.25243604` (16 tables, v2.0.0) or figshare `10.6084/m9.figshare.35336998` — both are superseded snapshots of an earlier, smaller set. `CITATION.cff` in the source repository is authoritative, and BibTeX / APA / MLA / Chicago are on <https://reewii.com/pages/cite-reewii-open-data>.

Source repository: <https://github.com/REEWII-hub/reewii-open-data> · Landing page with field dictionaries: <https://reewii.com/pages/open-data>

Two decision pages built from these tables, one question each:

- **Apartment furniture clearance chart** — studio, 1-bed and 2-bed layouts, worked from the clearance rows: a 10×10 ft room takes a full mattress with 18 in spare (R15) but not a king (R13 needs 124 in, 120 in available). <https://reewii.com/pages/apartment-furniture-clearance-chart>
- **ADA vs design guideline clearance** — mandatory minimum vs design convention, row by row: table edge to wall 42 in in P05 against 60 in in P09 (18 in apart); a 36 in counter surface sits 2 in above the ADA 902.3 limit of 34 in (B01 vs C06). <https://reewii.com/pages/ada-vs-design-guideline-clearance>

Same files, same row ids, elsewhere:

- Archival copy with DOI **10.5281/zenodo.25243603**: <https://doi.org/10.5281/zenodo.25243603>
- Archival copy with DOI **10.7910/DVN/QESCI5** in Harvard Dataverse - **withdrawn in December 2026** at the repository's request; do not cite that DOI.
- Kaggle mirror: <https://www.kaggle.com/datasets/reewiishop/reewii-open-data>
- Source of truth: <https://github.com/REEWII-hub/reewii-open-data>

