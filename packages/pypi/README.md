# reewii-open-data

US furniture dimensions and clearance data as plain CSV: **25 tables, 287 rows, inches, no dependencies.**

Most furniture specs stop at the product. A 60 inch dresser is 60 inches until the drawer is pulled out and it becomes 78. This package carries both numbers, plus the clearance each piece needs so a room still works after the furniture is in it.

Maintained by [ReeWii](https://reewii.com). Dataset hub: [reewii.com/pages/open-data](https://reewii.com/pages/open-data)

## Install

```bash
npm install reewii-open-data
```

## Use

```js
const data = require('reewii-open-data');

data.list();          // 24 table names
data.load('sofa-seat-room');   // rows as objects
data.table('rug-size-room');   // { name, columns, rows, count }
```

Filter by exact match or predicate:

```js
// How much walkway does a 3 seat sofa leave past the coffee table?
const rows = data.load('sofa-seat-room', (r) => r.seats === 3 && r.two_seat === false);
```

```js
// Rug minimum size for a living room with a 84 inch sofa
const rugs = data.load('rug-size-room', { furniture: 'Three-seat sofa' });
console.log(rugs[0].rug_min_width_in, rugs[0].rug_min_depth_in);
```

## Tables

| table | rows | what it answers |
|---|---|---|
| `sofa-seat-room` | 10 | sofa width, seat depth, walkway past a coffee table |
| `rug-size-room` | 10 | rug size that fits a given piece and room |
| `mattress-sizes` | 10 | US mattress and bed frame footprints |
| `dresser-clearance` | 10 | drawer extension and the space in front of it |
| `coffee-table-room` | 10 | table to sofa gap, table to TV gap |
| `dining-table-room` | 10 | table size for a seat count, chair pullout |
| `kitchen-island-aisle` | 10 | aisle width between island and counters |
| `tv-viewing-distance` | 10 | screen size to viewing distance |
| `bedroom-circulation` | 10 | path width around a bed |
| `closet-aisle` | 10 | reach in closet and walk in closet aisles |
| `wardrobe-closet-depth` | 10 | hanging depth by garment type |
| `bookshelf-depth` | 10 | shelf depth by item type |
| `furniture-clearances` | 35 | one row per piece, all clearances |
| ... | | 25 tables in total, run `list()` |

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
ReeWii Open Data (2026). Furniture dimension and clearance datasets for US homes, v2.4.0.
DOI 10.5281/zenodo.25448057
```

Concept DOI: `10.5281/zenodo.25243603`

## License

Data: CC BY 4.0. Attribution required, commercial use allowed.

## Links

- Dataset hub - https://reewii.com/pages/open-data
- Source - https://github.com/REEWII-hub/reewii-open-data
- Hugging Face - https://huggingface.co/datasets/reewii/reewii-open-data
- Kaggle - https://www.kaggle.com/datasets/reewiishop/reewii-open-data
