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
| Sofa seats & room fit | 10 | <https://reewii.com/pages/sofa-sizes> | `data/sofa-seat-room.csv` / `.json` |
| Dining table seats & room fit | 12 | <https://reewii.com/pages/dining-table-sizes> | `data/dining-table-room.csv` / `.json` |
| Wardrobe & closet depth | 12 | <https://reewii.com/pages/closet-depth-sizes> | `data/wardrobe-closet-depth.csv` / `.json` |
| Rug size & room fit | 14 | <https://reewii.com/pages/rug-sizes> | `data/rug-size-room.csv` / `.json` |
| Coffee table size & room fit | 10 | <https://reewii.com/pages/coffee-table-sizes> | `data/coffee-table-room.csv` / `.json` |
| TV size & viewing distance | 8 | <https://reewii.com/pages/tv-size-viewing-distance> | `data/tv-viewing-distance.csv` / `.json` |

All eight are v1.0.0, last verified 2026-12-15 — 98 rows in total. `datasets.json` is the
machine-readable index of the repo, and it is what the build and validation scripts read — there is
no second list to maintain.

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

## 3. Sofa seats & room fit (v1.0.0, 10 rows)

Loveseat through L-shaped sectional: what each configuration occupies, and the two different rooms
it needs. A sofa has a *wall* requirement and a *floor* requirement, and they are not the same
number — that is the confusion this dataset removes.

| Column | Value | Meaning |
| --- | --- | --- |
| `end_clear_in` | 6 | Clear space at each end of the sofa, next to a wall or a lamp table |
| `back_clear_in` | 0 | Space behind the back — 0 when it sits against a wall, 4 for a recliner |
| `front_walkway_in` | 36 | Walkway in front of the sofa, no coffee table |
| `coffee_gap_in` | 18 | Gap between the sofa front and a coffee table |
| `coffee_table_depth_in` | 24 | Coffee table depth |
| `walkway_past_table_in` | 30 | Walkway past the far side of the coffee table |

```
room_width_in        = width_in + 2 × end_clear_in
room_depth_in        = back_clear_in + depth_in + front_walkway_in
room_depth_coffee_in = back_clear_in + depth_in + coffee_gap_in
                       + coffee_table_depth_in + walkway_past_table_in
```

A standard 3-seat sofa is 84 × 38 in: wall 96 in, floor 74 in, 110 in with a coffee table in front.
`room_width_in` here is a **wall length**, not a room width — do not add it to `room_depth_in` and
call the result a room. Nine rows are `industry_standard` (published retail footprints); the
L-shaped sectional is `reewii_standard`, because no two makers size a sectional the same way.

## 4. Dining table seats & room fit (v1.0.0, 12 rows)

Thirty-six inch round through 96 in rectangular, across round, square, rectangular and oval shapes.
Two things a table size chart leaves out: how many people actually fit, and how much room the chairs
need behind them.

| Column | Value | Meaning |
| --- | --- | --- |
| `per_seat_in` | 24 | Table edge each diner needs (22 in is tight, 28–30 in is generous) |
| `pull_out_in` | 36 | From the table edge to the wall, so a chair can be pushed back |
| `walkway_behind_in` | 44 | From the table edge when someone walks behind a seated guest |

```
seats           = 2 × floor((length_in − 12) ÷ per_seat_in) + 2   # 12 in = the two unusable corners
seats_max       = 2 × floor(length_in ÷ per_seat_in) + 2
room_length_in  = length_in + 2 × pull_out_in
room_width_in   = width_in  + 2 × pull_out_in
room_*_walk_in  = same, with walkway_behind_in instead of pull_out_in
```

A 72 × 36 in table seats 6 comfortably (8 if the corners are pressed into service) and needs a
144 × 108 in room, or 160 × 124 in where people walk behind the chairs. Round tables do not follow
the seat formula — the edge is a curve — which is why `seats` is stored per row rather than derived.

---

## 5. Wardrobe & closet depth (v1.0.0, 12 rows)

Fifteen inch shelving run through an 84 in two-sided walk-in, grouped by door type — because the
door is what decides whether a 24 in closet fits the room. Everything a closet chart leaves out:
the track depth the door eats, the floor the open door needs, and the aisle left standing.

| Column | Value | Meaning |
| --- | --- | --- |
| `interior_depth_in` | 24 | Clear inside depth for hanging (22 in is the tightest that works) |
| `door_zone_in` | 2 | Track depth the door system consumes inside the opening |
| `swing_in` | 0–32 | Clear floor needed in front when the door is open |
| `aisle_in` | 36 | Walk-in aisle between storage walls (24 in is the published minimum) |

```
footprint_in        = interior_depth_in + door_zone_in + swing_in
room_depth_in       = walk_in ? interior_depth_in + aisle_in + opposite_depth_in : footprint_in
aisle_effective_in  = aisle_in − swing_in        # what is left while an inswing door is open
```

A 24 in hanging box is a 26 in footprint with sliding doors, 37 in behind a four-panel bifold and
54 in behind a 30 in hinged door. A one-sided walk-in is 60 in deep, a two-sided one 84 in, and a
60 in closet with an inswing 30 in door leaves 6 in of aisle while that door is open.

---

## 6. Rug size & room fit (v1.0.0, 14 rows)

What size rug each layout actually needs. The minimum rug rectangle is derived per row from the
furniture and the clearance its use requires; the standard size is then the smallest nominal size
that covers that rectangle, in either orientation.

| `source_type` | Meaning | Count |
| --- | --- | --- |
| `living_room_guidance` | 8 in past each sofa end, 18 in in front of the seat | 4 |
| `dining_room_guidance` | 24 in beyond every table edge (the chair pull-out) | 4 |
| `bedroom_guidance` | 18 in each side of the bed, 24 in past the foot | 4 |
| `hallway_guidance` | 6 in of bare floor on each side of a runner | 2 |

```
rug_min_width_in = runner_gap ? hallway_width − 2 × side : furniture_width + 2 × side
rug_min_depth_in = runner_gap ? run_length            : furniture_depth + front + back
```

The four rules pull in opposite directions, which is the useful part: in a living room, dining room
or bedroom the furniture is fixed and the rug grows to cover the clearance; in a hallway the room is
fixed and the runner shrinks to leave it. A three-seat sofa needs 100 × 56 in and gets there with a
6 × 9 turned long-side-along; a queen bed needs 96 × 104 in and takes an 8 × 10 as laid; a table for
eight needs 144 × 88 in and takes a 9 × 12 turned; a 36 in hallway takes a 24 in runner and nothing
wider.

`orientation` is the column that keeps this honest: a standard size that only works turned is never
reported as a straight fit, and `nearest_standard` is the smallest size by area that covers the
rectangle — not the next one up.

---

## 7. Coffee table size & room fit (v1.0.0, 10 rows)

How long and how deep a coffee table should be for a given sofa, and — the number nobody publishes —
how much floor it actually takes.

| `source_type` | Meaning | Count |
| --- | --- | --- |
| `furniture_guidance` | Length half to two-thirds of the seating width, top within 4 in of the seat, 18 in gap | 6 |
| `reewii_standard` | 30 in depth tier for seating deeper than 40 in; 24 in walkway | 4 |

```
table_length_min_in = sofa_width_in / 2
table_length_max_in = sofa_width_in * 2 / 3
table_height_in    = seat_height_in − 2          (inside the published 4 in band)
room_depth_in      = sofa_depth_in + gap_in + table_depth_in + walkway_in
```

`room_depth_in` is the whole point: a 24 in table costs 104 in of floor in front of a three-seat
sofa, because 18 in of walking gap and 24 in of walkway sit on either side of it. A 120 × 96 in
sectional pushes a row to 168 in. Depth is 24 in up to 40 in of sofa depth and 30 in beyond, which is
the one editorial tier in the set.

---

## 8. TV size & viewing distance (v1.0.0, 8 rows)

How far the seat should be from a screen of each size, at three published viewing angles, and how
deep the room has to be to hold the recommended one.

| `source_type` | Meaning | Count |
| --- | --- | --- |
| `published_standard` | 16:9 geometry, 30 deg SMPTE EG-18 mixed-use angle, 40 deg THX immersive angle | 8 |
| `reewii_standard` | Room chain (sofa depth + walkway) and the 42 in mount height — our figures, held in their own columns | — |

```
screen_w_in     = screen_size_in * 16 / sqrt(337)
screen_h_in     = screen_size_in *  9 / sqrt(337)
frame_w_in      = screen_w_in + 0.8            (0.4 in bezel per side)
dist_X_in       = screen_w_in / (2 * tan(X / 2))   X = 40, 30, 20 degrees
room_depth_in   = dist_recommended_30_in + sofa_depth_in + walkway_in
```

A 65 in screen is 106 in from the seat at 30 degrees, 78 in at 40, and 161 in at 20 — the same
television, three published answers, a spread of 83 in. Because the room also holds a 38 in sofa and
a 24 in walkway, that set costs 168 in of room depth. The 30 degree tier is the default because it is
the one most US living rooms can actually hold.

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

ReeWii. (2026). ReeWii Sofa Seat & Room Fit Dataset (v1.0.0) [Data set].
https://github.com/REEWII-hub/reewii-open-data/data/sofa-seat-room.csv

ReeWii. (2026). ReeWii Dining Table Seat & Room Fit Dataset (v1.0.0) [Data set].
https://github.com/REEWII-hub/reewii-open-data/data/dining-table-room.csv

ReeWii. (2026). ReeWii Wardrobe & Closet Depth Dataset (v1.0.0) [Data set].
https://github.com/REEWII-hub/reewii-open-data/data/wardrobe-closet-depth.csv

ReeWii. (2026). ReeWii Rug Size & Room Fit Dataset (v1.0.0) [Data set].
https://github.com/REEWII-hub/reewii-open-data/data/rug-size-room.csv

ReeWii. (2026). ReeWii Coffee Table Size & Room Fit Dataset (v1.0.0) [Data set].
https://github.com/REEWII-hub/reewii-open-data/data/coffee-table-room.csv
```

`CITATION.cff` is included, so GitHub's "Cite this repository" button produces a citation
automatically. When you quote a single number, name the row id (`C01`, `M05`, `S03`, `D09`, `B03`)
and its `source_type` — that is enough for a reader to reproduce the claim.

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
