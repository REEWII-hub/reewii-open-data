---
license: cc-by-4.0
language:
  - en
pretty_name: ReeWii Open Data - furniture sizing and clearance
version: 2.5.0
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
  - config_name: lighting-placement
    data_files: data/lighting-placement.csv
  - config_name: sectional-sofa-depth
    data_files: data/sectional-sofa-depth.csv
  - config_name: bunk-bed-clearance
    data_files: data/bunk-bed-clearance.csv
  - config_name: outdoor-cover-size
    data_files: data/outdoor-cover-size.csv
---

# ReeWii Open Data — 28 US furniture sizing and clearance datasets

![ReeWii Open Data](assets/reewii-cover-1128x568.jpg)

331 rows across 28 tables, for the two questions a room plan has to answer: how big is the piece, and how much floor does it cost once somebody uses it.

Each row carries a stable id (`F07`, `K03`, `A08`), the inputs it was computed from, the result, and a named clearance standard. Inputs and results sit in separate columns, so the arithmetic can be re-run instead of copied.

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
| 25 | Lighting Placement Heights | 12 | `data/lighting-placement.csv` |
| 26 | Sectional Sofa Depth & Room Fit | 14 | `data/sectional-sofa-depth.csv` |
| 27 | Bunk Bed Clearance & Guardrail | 14 | `data/bunk-bed-clearance.csv` |
| 28 | Outdoor Furniture Cover Size | 16 | `data/outdoor-cover-size.csv` |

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
| Lighting Placement Heights | <https://reewii.com/pages/lighting-placement> |
| Sectional Sofa Depth & Room Fit | <https://reewii.com/pages/sectional-sofa-depth> |
| Bunk Bed Clearance & Guardrail | <https://reewii.com/pages/bunk-bed-clearance> |
| Outdoor Furniture Cover Size | <https://reewii.com/pages/outdoor-cover-size> |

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

Data files are CC BY 4.0. Attribute "ReeWii Open Data, reewii.com". Cite the version you used: ids are stable, links and verification dates move. `CITATION.cff` in the source repository is authoritative.

Source repository: <https://github.com/REEWII-hub/reewii-open-data> · Landing page with field dictionaries: <https://reewii.com/pages/open-data>

Same files, same row ids, elsewhere:

- Concept DOI (always newest release) **10.5281/zenodo.25243603**: <https://doi.org/10.5281/zenodo.25243603>
- This release, v2.5.0 (28 tables, 331 rows, 2026-12-27), version DOI **10.5281/zenodo.25672388**: <https://doi.org/10.5281/zenodo.25672388>
- Archival copy with DOI **10.7910/DVN/QESCI5** in Harvard Dataverse — **withdrawn in December 2026** at the repository's request (content type not supported there); do not cite that DOI.
- Kaggle mirror: <https://www.kaggle.com/datasets/reewiishop/reewii-open-data>
- Source of truth: <https://github.com/REEWII-hub/reewii-open-data>
