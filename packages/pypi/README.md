# reewii-open-data

US furniture dimensions and clearance data as plain CSV: **28 tables, 331 rows, inches, no dependencies.**

Most furniture specs stop at the product. A 60 inch dresser is 60 inches until the drawer is pulled out and it becomes 78. This package carries both numbers, plus the clearance each piece needs so a room still works after the furniture is in it.

Maintained by [ReeWii](https://reewii.com). Dataset hub: [reewii.com/pages/open-data](https://reewii.com/pages/open-data)

## Install

```bash
pip install reewii-open-data
```

## Use

```python
import reewii_open_data as rod

rod.list_tables()               # 25 table names
rod.table('rug-size-room')      # rows as dicts, numeric cells coerced
rod.columns('rug-size-room')    # column names
rod.meta()                      # version, license, DOI, tables, rows
```

Filter by exact match or predicate:

```python
# How much walkway does a 3 seat sofa leave past the coffee table?
rows = rod.load('sofa-seat-room', seats=3)

# Rug minimum size for a living room with an 84 inch sofa
rugs = rod.load('rug-size-room', where=lambda r: (r.get('furniture_width_in') or 0) >= 84)
print(rugs[0]['rug_min_width_in'], rugs[0]['rug_min_depth_in'])
```

## Tables

| table | rows | what it answers |
|---|---|---|
| `sofa-seat-room` | 10 | sofa width, seat depth, walkway past a coffee table |
| `rug-size-room` | 14 | rug size that fits a given piece and room |
| `mattress-sizes` | 9 | US mattress and bed frame footprints |
| `dresser-clearance` | 8 | drawer extension and the space in front of it |
| `coffee-table-room` | 10 | table to sofa gap, table to TV gap |
| `dining-table-room` | 12 | table size for a seat count |
| `dining-chair-pullout` | 14 | chair pull-out behind a seated diner |
| `kitchen-island-aisle` | 10 | aisle width between island and counters |
| `tv-viewing-distance` | 8 | screen size to viewing distance |
| `bedroom-circulation` | 15 | path width around a bed |
| `closet-aisle` | 15 | reach in and walk in closet aisles |
| `wardrobe-closet-depth` | 12 | hanging depth by garment type |
| `bookshelf-depth` | 10 | shelf depth by item type |
| `nightstand-height` | 9 | nightstand top against mattress top |
| `sideboard-depth` | 8 | sideboard depth against doorway swing |
| `bar-stool-height` | 13 | counter height to seat height |
| `bathroom-vanity-clearance` | 10 | vanity to wall and door clearances |
| `crib-clearance` | 13 | crib to wall and furniture gaps |
| `curtain-rod-length` | 9 | rod length and extension past the frame |
| `desk-chair-clearance` | 8 | desk depth plus roll-back room |
| `doorway-stair-clearance` | 12 | what still passes a door and a stair turn |
| `laundry-clearance` | 13 | washer and dryer door swing |
| `lighting-placement` | 12 | pendant, sconce and recessed heights |
| `wall-art-height` | 10 | art centre height and width by wall |
| `furniture-clearances` | 23 | one row per piece, all clearances |

`rod.list_tables()` returns all 25 names.

## Every row says where the number comes from

The rows do not mix law and rule of thumb. Each row carries:

- `source_type` - `ada_code`, `regulation`, `published_standard`, `industry_standard`, `reewii_constant`
- `source_ref` - the wording the number is based on
- `source_url` - a public page for the claim
- `last_verified` - date the row was last checked

Rows marked `ada_code` are legal requirements for covered buildings. Rows marked `industry_standard` or `reewii_constant` are planning guidance for ordinary homes. Use them accordingly.

## Scope

US residential interiors, inches only, no metric conversion. Not a compliance checklist for a specific building.

## Cite

```
ReeWii Open Data (2026). Furniture dimension and clearance datasets for US homes, v2.5.0.
DOI 10.5281/zenodo.25672388
```

Concept DOI: `10.5281/zenodo.25243603` (always resolves to the latest version)

## License

Data: CC BY 4.0. Attribution required, commercial use allowed.

## Links

- Dataset hub - https://reewii.com/pages/open-data
- Cite this dataset - https://reewii.com/pages/cite-reewii-open-data
- Source - https://github.com/REEWII-hub/reewii-open-data
- Hugging Face - https://huggingface.co/datasets/reewii/reewii-open-data
- Kaggle - https://www.kaggle.com/datasets/reewiishop/reewii-open-data
