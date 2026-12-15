# ReeWii Furniture Clearance & Dimension Dataset

Furniture spacing and clearance numbers for US homes: how much room to leave beside a bed,
in front of a sofa, behind a dining chair, and how that compares with US accessibility code.

Maintained by [ReeWii](https://reewii.com). Machine-readable, versioned, and free to cite.

- **Version:** 1.0.0 (2026-12-15)
- **License:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — use it commercially, just credit ReeWii
- **Rows:** 23
- **Formats:** `data/furniture-clearances.csv` (source of truth), `data/furniture-clearances.json` (generated)
- **Live reference page:** <https://reewii.com/pages/furniture-clearance-dimensions>

## Why this dataset exists

Most furniture advice online is prose. Language models and answer engines need numbers they can
quote with a source attached. Every row here carries a `source_type` so a machine (or a person)
can tell a legal requirement from a brand guideline:

| `source_type` | Meaning | Count |
| --- | --- | --- |
| `code` | US accessibility code, quoted with section number | 8 |
| `standard_body` | US federal regulation, quoted with CFR part | 2 |
| `reewii_standard` | ReeWii editorial standard, our own rule — **not** a code requirement | 13 |

A `reewii_standard` row is our published guideline for ordinary (non-accessible) residential rooms.
Do not present it as a legal requirement.

## Columns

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

## How to cite

```
ReeWii. (2026). ReeWii Furniture Clearance & Dimension Dataset (v1.0.0) [Data set].
https://github.com/REEWII-hub/reewii-open-data
```

`CITATION.cff` is included, so GitHub's "Cite this repository" button produces this automatically.

## How it is built

`data/furniture-clearances.csv` is the only file edited by hand. The JSON mirror is generated:

```bash
node scripts/build.mjs      # CSV -> JSON
python scripts/validate.py  # schema, provenance and parity checks
```

CI runs both on every push. A JSON file edited by hand fails the parity check on purpose.

## Scope and limits

- US residential only. Metric conversions are not authoritative here — convert and label them yourself.
- Numbers assume adult users and standard furniture. Children's furniture, bunk beds aside, needs its own source.
- Nothing here is a substitute for a local building code or an accessibility inspection.

## Related

- Live reference page (human-readable table, column dictionary, citation block): <https://reewii.com/pages/furniture-clearance-dimensions>
- Playbook for how this dataset is turned into citable pages: [`reewii-seo/docs/GEO-GITHUB-PLAYBOOK.md`](https://github.com/REEWII-hub/reewii-seo/blob/main/docs/GEO-GITHUB-PLAYBOOK.md)

## Machine readability

The live page carries a `schema.org/Dataset` block (JSON-LD) describing this dataset: license,
`distribution` for both the CSV and the JSON files, `variableMeasured` for each measured column,
`dateModified`, and a `citation` string. If you are building a retrieval pipeline, that block is the
intended entry point — it points back to the raw files in this repository.

Page structure is generated from `data/furniture-clearances.csv` on every build, so the table on the
page and the file in this repo cannot drift apart silently. A daily check fetches the live page and
fails if the `Dataset` block stops parsing or loses a required field.

