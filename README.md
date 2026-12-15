# ReeWii Open Data

Public furniture dimension data for US homes, published as CSV and JSON so people and machines can
quote the same number. Maintained by [ReeWii](https://reewii.com). Versioned, licensed
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), free to use commercially with credit.

Every row carries a stable id and a `source_type`, so a legal requirement is never mistaken for a
brand guideline. The dataset catalogue page is <https://reewii.com/pages/open-data>.

## Datasets

| Dataset | Rows | Live page | Files |
| --- | --- | --- | --- |
| Furniture clearance & dimension | 23 | <https://reewii.com/pages/furniture-clearance-dimensions> | `data/furniture-clearances.csv` / `.json` |
| Mattress sizes & room fit | 9 | <https://reewii.com/pages/mattress-sizes> | `data/mattress-sizes.csv` / `.json` |

Both are v1.0.0, last verified 2026-12-15. `datasets.json` is the machine-readable index of the
repo, and it is what the build and validation scripts read — there is no second list to maintain.

---

## 1. Furniture clearance & dimension (v1.0.0, 23 rows)

How much room to leave beside a bed, in front of a sofa, behind a dining chair — and how that
compares with US accessibility code.

| `source_type` | Meaning | Count |
| --- | --- | --- |
| `code` | US accessibility code, quoted with section number | 8 |
| `standard_body` | US federal regulation, quoted with CFR part | 2 |
| `reewii_standard` | ReeWii editorial standard, our own rule — **not** a code requirement | 13 |

A `reewii_standard` row is our published guideline for ordinary (non-accessible) residential rooms.
Do not present it as a legal requirement.

| Column | Notes |
| --- | --- |
| `id` | Stable row id. Never reuse or renumber. |
| `item` | Furniture or feature the number applies to |
| `dimension_type` | What is being measured (`clear_width`, `height`, `gap`, `depth_behind_seat`, …) |
| `min_value` / `recommended_value` / `max_value` | Inches. Empty means "no bound / not applicable". |
| `unit` | Always `in` in v1.0.0 |
| `constraint_condition` | The situation the number applies to. Read this before quoting. |
| `source_type` | `code` / `standard_body` / `reewii_standard` |
| `source_ref` | Section number, CFR part, or standard name |
| `source_url` | Canonical source link (required for `code` and `standard_body`) |
| `last_verified` | Date the number was last checked against its source |

## 2. Mattress sizes & room fit (v1.0.0, 9 rows)

Twin through California king, including the split sizes, plus the frame footprint and the
wall-to-wall room each one needs. Two questions this answers that a size chart alone does not:
what the *frame* adds, and how much wall clearance the room has to have.

Mattress dimensions are retail standard sizes (`industry_standard`, published size charts, exact
length varies about 0.5 in by maker). The three numbers that turn a mattress size into a room
requirement are ReeWii editorial standards, and they sit in the file as columns so every derived
value is reproducible by hand:

| Column | Value | Meaning |
| --- | --- | --- |
| `frame_rail_in` | 2 | Rail and upholstery allowance per side |
| `headboard_in` | 3 | Headboard depth at the wall end |
| `walkway_side_in` | 30 | Walkway on each side of the bed |
| `clearance_foot_in` | 36 | Clearance from the foot of the bed |

```
frame_width_in  = width_in  + 2 × frame_rail_in
frame_length_in = length_in + headboard_in
room_width_in   = frame_width_in  + 2 × walkway_side_in
room_length_in  = frame_length_in + clearance_foot_in
```

If a room is tighter, subtract from `room_width_in` — 24 in walkways instead of 30 in is
`frame_width_in + 48`. That is arithmetic on the same row, not a second opinion.

| Column | Notes |
| --- | --- |
| `id` | Stable row id (`M01`…). Never reused. |
| `size` / `size_class` | Size name; `compact` / `standard` / `split` |
| `width_in` / `length_in` | Mattress footprint, inches |
| `width_cm` / `length_cm` | Converted at 2.54 cm/in, rounded to whole cm |
| `maker_tolerance_in` | How much a real mattress may differ from the nominal size |
| `frame_*`, `room_*` | Derived per the formulas above |
| `typical_sleepers` | Who the size is actually for — context, not a measurement |
| `source_type` / `source_ref` / `source_url` | Provenance of the *mattress dimensions* |
| `last_verified` | Date last checked |

---

## How it is built

The CSV files are the only data edited by hand. The JSON mirrors are generated:

```bash
node scripts/build.mjs      # every CSV in datasets.json -> JSON mirror
python scripts/validate.py  # schema, provenance and CSV/JSON parity, per dataset
```

CI runs both on every push. A JSON file edited by hand fails the parity check on purpose.

## How to cite

```
ReeWii. (2026). ReeWii Furniture Clearance & Dimension Dataset (v1.0.0) [Data set].
https://github.com/REEWII-hub/reewii-open-data/data/furniture-clearances.csv

ReeWii. (2026). ReeWii Mattress Size & Room Fit Dataset (v1.0.0) [Data set].
https://github.com/REEWII-hub/reewii-open-data/data/mattress-sizes.csv
```

`CITATION.cff` is included, so GitHub's "Cite this repository" button produces a citation
automatically. When you quote a single number, name the row id (`C01`, `M05`) and its
`source_type` — that is enough for a reader to reproduce the claim.

## Scope and limits

- US residential only. Metric columns are conversions, not independent measurements.
- Numbers assume adult users and standard furniture. Children's furniture, bunk beds aside, needs its own source.
- Nothing here is a substitute for a local building code or an accessibility inspection.

## Related

- Dataset catalogue: <https://reewii.com/pages/open-data>
- Human-readable tables, column dictionaries and citation blocks live on the dataset pages above
- Playbook for how these datasets become citable pages: [`reewii-seo/docs/GEO-GITHUB-PLAYBOOK.md`](https://github.com/REEWII-hub/reewii-seo/blob/main/docs/GEO-GITHUB-PLAYBOOK.md)

## Machine readability

Each live page carries a `schema.org/Dataset` block: license, `distribution` for both the CSV and
the JSON, `variableMeasured` for each measured column, `dateModified`, `isPartOf` pointing at the
catalogue, and a `citation` string. If you are building a retrieval pipeline, that block is the
intended entry point — it points back to the raw files here. The catalogue page carries a
`schema.org/DataCatalog` listing every dataset in one place.

Tables on the pages are generated from the CSVs on every build, so the page and the file cannot
drift apart silently. A daily check fetches each live page and fails if the structured data stops
parsing or loses a required field.
