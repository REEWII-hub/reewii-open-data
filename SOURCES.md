# Sources and licensing

Every row is traceable to a named origin. This file records what each origin means, what license
applies to it, and what we are allowed to publish. Dataset-specific notes follow the shared section.

## Shared: `reewii_standard` — our own editorial standard

**Source:** ReeWii editorial standard v1.0, compiled by our own team. No third-party document is
copied. No `source_url` is given because the source is us.

**Status:** original content, published by us under CC BY 4.0.

These rows are our recommendation for ordinary residential rooms — the distance people actually
need to walk, sit, pull out a drawer and get into bed. They are **not** legal requirements and must
never be labeled as such. If you disagree with a number, open an issue with the measurement that
contradicts it and we will revise the row and bump the version.

## What we deliberately do not include

- **Paid standards bodies.** ANSI/BIFMA (furniture testing) and NKBA (kitchen and bath guidelines)
  publish copyrighted tables. We do not reproduce them. Where a customer asks for those numbers,
  link to the standard, do not copy the table.
- **Manufacturer catalogs.** Product dimensions change without notice and the catalogs are
  copyrighted. Per-product measurements belong in our own product metafields, not in this dataset.
- **Price data.** Out of scope by design.

---

# Dataset 1 — furniture clearances (`data/furniture-clearances.csv`)

## 1. `code` — US accessibility code

**Source:** 2010 ADA Standards for Accessible Design (U.S. Department of Justice).
<https://www.ada.gov/law-and-regs/design-standards/2010-stds/>

**Status:** US federal government work, **public domain**. Section numbers are quoted verbatim
so anyone can check the number against the code text.

| Row | Section |
| --- | --- |
| C01 Accessible route clear width | 403.5.1 |
| C02 Doorway clear width | 404.2.3 |
| C03 Wheelchair turning space | 304.3.1 |
| C04 / C05 Clear floor space | 305.3 |
| C06 Dining or work surface height | 902.3 |
| C07 Wall-mounted object protrusion | 307.2 |
| C08 Unobstructed side reach | 308.2.1 |

**Important:** these are *accessibility* minimums, not comfort recommendations for every room.
Quoting C01 as "your living room walkway must be 36 inches" is a misreading — it applies to an
accessible route. That is why `constraint_condition` exists and must always be published with the row.

## 2. `standard_body` — US federal regulation

**Source:** 16 CFR Part 1213 (Safety Standard for Bunk Beds), eCFR.
<https://www.ecfr.gov/current/title-16/chapter-II/subchapter-B/part-1213>

**Status:** US federal regulation text, public domain.

| Row | Provision |
| --- | --- |
| S01 Bunk bed guardrail height | 1213.4 (guardrail at least 5 in above mattress) |
| S02 Guardrail opening | 1213.4 (openings sized to prevent entrapment) |

---

# Dataset 2 — mattress sizes (`data/mattress-sizes.csv`)

## `industry_standard` — US retail mattress size

**Source:** published US size charts, e.g. <https://sleepessentials.com/mattress-size-chart/>
(cross-checked against Sleep Foundation and manufacturer size tables: Twin 38 × 75, Twin XL
38 × 80, Full 54 × 75, Full XL 54 × 80, Queen 60 × 80, King 76 × 80, California King 72 × 84).

**Status:** dimensions are facts, not creative expression; the size names are industry usage. No
table is copied verbatim — we keep the eight widths and lengths and nothing else. Exact length
varies by about 0.5 in between makers, which is what `maker_tolerance_in` records rather than
pretending to a precision the industry does not have.

Split sizes are composition, not measurement: a split king is two Twin XL halves side by side.
Those two rows carry no URL because there is nothing to link — the arithmetic is in `source_ref`.

## What is editorial on this dataset

The mattress dimensions are not ours. The four constants that turn a size into a room requirement
are:

| Constant | Value | Basis |
| --- | --- | --- |
| `frame_rail_in` | 2 in per side | Rail and upholstery allowance on the frames we sell |
| `headboard_in` | 3 in | Headboard depth at the wall end |
| `walkway_side_in` | 30 in | Editorial: a walkway you can pass without turning sideways |
| `clearance_foot_in` | 36 in | Editorial: enough to walk past the foot of the bed |

They are columns, not prose, so anyone can re-derive `room_width_in` and `room_length_in` from the
file. Change a constant and every row changes with it — that is the point of publishing them.

---

# Dataset 3 — sofa seats and room fit (`data/sofa-seat-room.csv`)

## `industry_standard` — US retail sofa size

**Source:** published US sofa and loveseat size ranges, e.g.
<https://roomsketch3d.com/help/dimensions/sofa-and-loveseat-dimensions>, cross-checked against
retail dimension charts (loveseat 50–64 in wide, 3-seat 78–88 in, sectional 110–130 in). Row-level
links are in `source_url`.

**Status:** dimensions are facts, not creative expression. What we publish is the footprint per
configuration, not a copied size table. Depth varies by 2–4 in between makers, which is why
`depth_in` is one number per configuration rather than a range.

## What is editorial on this dataset

The sofa footprints are not ours. The six constants that turn a sofa into a wall and floor
requirement are:

| Constant | Value | Basis |
| --- | --- | --- |
| `end_clear_in` | 6 in per side | Editorial: enough to reach a lamp or a radiator at the end |
| `back_clear_in` | 0 / 4 in | 0 against a wall; 4 for a recliner that needs to lean back |
| `front_walkway_in` | 36 in | Editorial: passing lane in front of a sofa with no table |
| `coffee_gap_in` | 18 in | Editorial: knee room between sofa and coffee table |
| `coffee_table_depth_in` | 24 in | Editorial: the depth we assume for a coffee table |
| `walkway_past_table_in` | 30 in | Editorial: passing lane past the far side of the table |

The L-shaped sectional row is `reewii_standard`, not `industry_standard`: sectional footprints are
configurable, so the row records one clearly labelled reference configuration rather than pretending
there is a single retail size.

---

# Dataset 4 — dining table seats and room fit (`data/dining-table-room.csv`)

## `industry_standard` — US retail dining table size and seat count

**Source:** published US seating charts and dining-room guidance, e.g.
<https://www.westelm.com/m/pages/ideas-and-advice/dining-room-rules-of-thumb/>, cross-checked
against RoomSketch3D, Chateau Concepts and Cannon's seating charts. Row-level links are in
`source_url`.

**Status:** table sizes are industry usage; the seat counts are what the charts publish, reconciled
where they disagree by one seat at the ends (comfortable count in `seats`, the squeeze count in
`seats_max`).

## What is editorial on this dataset

The table sizes are not ours. The three constants that turn a table into a room requirement are:

| Constant | Value | Basis |
| --- | --- | --- |
| `per_seat_in` | 24 in | Middle of the published 22–30 in range: what a US place setting needs |
| `pull_out_in` | 36 in | Editorial: chair pushed back plus a person standing up |
| `walkway_behind_in` | 44 in | Editorial: someone walking behind a seated guest |

Round and oval tables store their seat count per row rather than deriving it, because the edge is a
curve and the rectangular formula does not transfer.

---

# Dataset 5 — wardrobe and closet depth by door type (`data/wardrobe-closet-depth.csv`)

## `industry_standard` — US closet depth, aisle and door projection

**Source:** published US builder and closet-industry guides, cited row by row in `source_url`:
Advanced Custom Cabinets & Closets (hanging depth, shelf depth), Lily Ann Cabinets (walk-in width
and rod heights), Bettesworth Construction (reach-in and coat closet depth), Creative Closets
(hinged-door swing), ClosetBlueprint (door types and what each needs in front), and a Custom Door &
Mirror bifold specification sheet for panel projection (about 5.5 in per pair, 11 in for a
four-panel opening).

**Status:** industry usage, not a code requirement. Where guides disagree the row keeps the common
figure and says so in `source_ref`; the 22 in figure appears as the tightest workable hanging depth,
not as the standard.

## What is editorial on this dataset

| Constant | Value | Basis |
| --- | --- | --- |
| `aisle_in` | 36 in | Planning standard between storage walls; 24 in is the published minimum |
| `opposite_depth_in` = 18 | 18 in | Editorial: drawer run opposite a hang wall (row C09) |
| rod heights | 60 in single | Middle of the published 60–68 in range for long garments |

## Arithmetic that is not stored as an opinion

```
footprint_in       = interior_depth_in + door_zone_in + swing_in
room_depth_in      = walk_in ? interior_depth_in + aisle_in + opposite_depth_in : footprint_in
aisle_effective_in = aisle_in − swing_in
```

`node scripts/build.mjs` writes the JSON; the page build in the site repository refuses to publish
if any row's stored `footprint_in`, `room_depth_in` or `aisle_effective_in` disagrees with these sums.

---

# Dataset 6 — rug size by room (`data/rug-size-room.csv`)

## Four clearance rules, four published sources

**Living room (`living_room_guidance`, rows L01–L04) —** about 8 in of rug past each sofa end and at
least 18 in in front of the seat, so the front legs stand on the rug and the back legs stay on the
floor. Quoted from shelter-magazine sizing guides, cited row by row in `source_url`.

**Dining room (`dining_room_guidance`, rows D01–D04) —** 24 in of rug beyond every table edge, the
distance a chair travels when it is pulled out and someone stands up. The most repeated figure in
dining-room guidance, and the largest of the four clearances.

**Bedroom (`bedroom_guidance`, rows B01–B04) —** 18 in of rug beside the bed and 24 in past the
foot, so the first step out of bed lands on rug.

**Hallway (`hallway_guidance`, rows H01–H02) —** 6 in of bare floor on each side of a runner, so the
runner reads as a path rather than as fitted carpet.

**Status:** all four are published rules of thumb, not code. Each is stored as a single figure rather
than a range, because a single figure can be checked against a tape measure.

## What is editorial on this dataset

| Constant | Value | Basis |
| --- | --- | --- |
| `rug_min_*` | derived | The minimum rectangle is arithmetic on the row, not a stored opinion |
| `nearest_standard` | by area | Smallest of ten common nominal sizes that covers the rectangle in either orientation |
| `orientation` | `as_laid` / `rotated` / `lengthwise` | Editorial: a standard size that only works turned is labelled as such, never as a straight fit |

The ten nominal sizes are 2 × 3, 2 × 6, 2 × 8, 2.5 × 8 runner, 3 × 5, 4 × 6, 5 × 8, 6 × 9, 8 × 10,
9 × 12, 10 × 14 and 12 × 15 — the range sold in US retail. Actual pieces run a little under nominal.

## Arithmetic that is not stored as an opinion

```
rug_min_width_in = runner_gap ? hallway_width − 2 × side : furniture_width + 2 × side
rug_min_depth_in = runner_gap ? run_length            : furniture_depth + front + back
```

`node scripts/build.mjs` writes the JSON; the page build in the site repository refuses to publish if
a stored `rug_min_width_in` or `rug_min_depth_in` disagrees with these sums, or if the chosen standard
size does not actually cover the minimum in its stated orientation.

---

# Dataset 7 — coffee table size by seating (`data/coffee-table-room.csv`)

## `furniture_guidance` — published coffee-table sizing (rows C01–C04, C09, C10)

**Source:** shelter and furniture-retail sizing guides, quoted row by row in `source_url`. The rules
are consistent across them: a table about half to two-thirds of the seating width, a top within 4 in
of the seat height, roughly 18 in of walking gap in front of the seat, and a 24 in standard depth.

**Status:** published rules of thumb, not code. Stored as single figures where the guides disagree
only in wording (the length is stored as a derived range instead, because that is what the rule
produces).

## `reewii_standard` — the deep-seat tier and the walkway (rows C05–C08)

**Source:** ReeWii editorial standard v1.0. Two constants, both labelled as ours:

| Constant | Value | Basis |
| --- | --- | --- |
| `table_depth_in` | 30 in above 40 in of sofa depth | Below that, 24 in; a 24 in table stops reading as a table in front of deep seating |
| `walkway_in` | 24 in in front of the table | 18 in is the published minimum; 24 in is what lets one person pass without the room reading as blocked |

## Arithmetic that is not stored as an opinion

```
table_length_min_in = sofa_width_in / 2
table_length_max_in = sofa_width_in * 2 / 3
table_height_in    = seat_height_in − 2
room_depth_in      = sofa_depth_in + gap_in + table_depth_in + walkway_in
```

`room_depth_in` is the floor the table costs, not the table depth. The page build refuses to publish
if any of these four disagree with the stored columns, or if the table height drifts more than 4 in
from the seat height.

---

# Dataset 8 — TV size and viewing distance (`data/tv-viewing-distance.csv`)

## `published_standard` — 16:9 geometry and the viewing angles (T01–T08)

**Source:** screen geometry plus the two published viewing-angle conventions, quoted once in
`source_url` for every row because the same rule produces all eight:

| Rule | Angle | Meaning |
| --- | --- | --- |
| SMPTE EG-18 | 30 deg horizontal field of view | mixed viewing; the tier the room chain uses |
| THX | 40 deg horizontal field of view | immersive, cinema-style |
| same formula, 20 deg | 20 deg | relaxed tier for long rooms and second rows |

**Status:** published rules, not code. Screen width and height come from the 16:9 diagonal; all three
distances come from the width, so any row can be recomputed with a calculator from its own columns.

## `reewii_standard` — the room chain and the mount height

**Source:** ReeWii editorial standard v1.0. Three constants, all labelled as ours and all stored as
columns rather than baked into the distances:

| Constant | Value | Basis |
| --- | --- | --- |
| `sofa_depth_in` | 38 in | standard three-seat sofa depth, the seating the screen is aimed at |
| `walkway_in` | 24 in | floor behind the sofa for passing; 18 in is the published minimum |
| `mount_center_in` | 42 in | screen centre at seated eye level |

No row is tagged `reewii_standard`, because the headline number on every row — the viewing
distance — is a published rule. The editorial figures live in their own columns, so a different sofa
depth does not invalidate the row.

## Arithmetic that is not stored as an opinion

```
screen_w_in   = screen_size_in * 16 / sqrt(337)
screen_h_in   = screen_size_in *  9 / sqrt(337)
frame_w_in    = screen_w_in + 0.8
dist_X_in     = screen_w_in / (2 * tan(X / 2))     X = 40, 30, 20
room_depth_in = dist_recommended_30_in + sofa_depth_in + walkway_in
```

The page build refuses to publish if a row's aspect ratio drifts from 16:9, if the distance tiers
fall out of order, or if `room_depth_in` stops equalling the sum.

---

# Dataset 9 — Kitchen island aisle (`data/kitchen-island-aisle.csv`)

## `published_standard` — NKBA aisles and door projections (8 rows)

**Source:** NKBA kitchen planning guidelines: 42 in work aisle for one cook, 48 in for two cooks, 36 in where the aisle is passage only. Appliance door projections (24 in dishwasher or oven, 36 in fridge) are published figures too.

## `reewii_standard` — seat depth, standing room, passage (2 rows)

| Constant | Value | Basis |
| --- | --- | --- |
| Seat depth behind an overhang | 32 in | A stool plus a seated person; the published guidance stops at the overhang |
| Standing room beside an open appliance door | 12 in | A person at the open door, measured from the door edge |
| Passage behind occupied stools | 16 in | Kept on top of the seat zone, not inside it |

## Arithmetic

```
seat_zone_in = overhang_in + 32
room_span_in = aisle_work_in + aisle_other_in + island_depth_in
```

---

# Dataset 10 — Desk & chair clearance (`data/desk-chair-clearance.csv`)

## `published_standard` — desk ergonomics (7 rows)

**Source:** published ergonomic desk sizing: 24 in minimum and 30 in working depth, 30 in of width per seated person, 36 in of chair pull-out, 36 in of passage behind the chair, 29-30 in seated height.

## `reewii_standard` — the 6 in, and the sit-stand band (1 row)

Ours: 6 in added to the chair pull-out so a chair back does not touch the wall, and the 28-48 in sit-stand travel.

## Arithmetic

```
chair_pull_in = 36 + 6
room_depth_in = depth_in + chair_pull_in + walkway_in
```

---

# Dataset 11 — Bookshelf depth (`data/bookshelf-depth.csv`)

## `published_standard` — book trim widths (5 rows)

**Source:** published book trim sizes measured across the spine: mass-market paperback 4.25 in, trade paperback 5.5, hardcover 6.5, art and oversize 9 or more.

## `code` — the aisle (carried as a column)

**Source:** ADA 2010 Standards 403.5.1. 36 in clear width for an accessible route in front of the unit. No row is tagged `code`, because the aisle is a column rather than a row: it applies to every shelf.

## `reewii_standard` — clearance and turning aisle (5 rows)

Ours: 1 in behind the deepest item, and a 42 in turning aisle in front of a unit deeper than 11 in.

## Arithmetic

```
used_depth_in  = deepest_item_in + 1
depth_waste_in = interior_depth_in − used_depth_in
room_depth_in  = interior_depth_in + aisle_in
```

---

# Dataset 12 — Curtain rod & panel (`data/curtain-rod-length.csv`)

## `published_standard` — every row (9 rows)

**Source:** published curtain sizing rules: rod 4-6 in past each side of the frame, panels about twice the rod length, rod 4 in above the frame or at the ceiling line. This dataset takes the generous end of the band (6 in) and says so.

## Arithmetic

```
rod_length_in       = window_width_in + 2 × extension_per_side_in
panel_pair_width_in = rod_length_in × 2
rod_height_in       = window_height_in + 4
ceiling_left_in     = ceiling_height_in − rod_height_in
```

The build refuses a row with less than 2 in between rod and ceiling, which is how the low-ceiling case is caught.

---

# Dataset 13 — Dresser clearance (`data/dresser-clearance.csv`)

## `published_standard` — bedroom planning (7 rows)

**Source:** published bedroom figures: 30 in minimum passage, 18-20 in dresser depth, 12 in of side clearance beside a dresser.

## `code` — the accessible route (carried as a column)

ADA 2010 Standards 403.5.1, 36 in, where the bedroom is on an accessible route. The 30 in column is the residential passage.

## `reewii_standard` — hand clearance and the tall chest (1 row)

| Constant | Value | Basis |
| --- | --- | --- |
| Hand clearance in front of an open drawer | 6 in | A hand on the drawer front, not just the box |
| Side clearance beside a chest above 40 in | 24 in | The top drawer is opened from the side |

## Arithmetic

```
drawer_depth_in = depth_in − 3
drawer_pull_in  = drawer_depth_in + 6
room_depth_in   = depth_in + drawer_pull_in + walkway_in
room_width_in   = width_in + side_clearance_in × 2
```

---

# Dataset 14 — Nightstand height (`data/nightstand-height.csv`)

## `industry_standard` — mattress thickness (6 rows)

**Source:** US retail mattress thickness by size class: 10-12 in innerspring, 12-14 in hybrid, 14-16 in pillow-top, 8-10 in foam. Thickness moves the band more than bed size does.

## `published_standard` + `reewii_standard`

Published: the nightstand top sits within 0-2 in of the mattress surface, 18-24 in wide, flush to the bed. Ours: the 2 in band itself, the 24 in reach zone from the pillow, and the 14 in minimum depth for a lamp base.

## Arithmetic

```
mattress_top_in     = bed_base_height_in + mattress_thickness_in
nightstand_h_min_in = mattress_top_in − 2
nightstand_h_max_in = mattress_top_in + 2
pair_width_in       = nightstand_w_in × 2 + gap_to_bed_in × 2
```

No row is tagged `published_standard` on its own: the band is derived from the mattress, which is the published part.

---

# Dataset 15 — Sideboard depth (`data/sideboard-depth.csv`)

## `published_standard` — dining-room guidance (6 rows)

**Source:** published dining-room guidance: sideboard 15-18 in deep and 30-36 in high, with 36 in of floor in front for serving.

## `reewii_standard` — walkway, bar depth, top area (2 rows)

Ours: the 36 in walkway behind the serving zone, the 20 in bar-cabinet depth, and the top-area check that rejects a unit too small to serve from.

## Arithmetic

```
room_span_in   = depth_in + service_zone_in + walkway_in
top_area_sq_in = length_in × depth_in
```

---

# Dataset 16 — Wall art hanging height (`data/wall-art-height.csv`)

## `published_standard` — two rules (6 rows)

**Source:** published gallery and hanging guidance: centre at 57-60 in above the floor, 6-8 in of wall between the art and the furniture below it, artwork 2/3 to 3/4 the width of that furniture.

## `reewii_standard` — the tie-breaker (4 rows)

Ours: the 57 in museum centre used where no furniture binds, and the 10 in maximum gap above a headboard.

## Arithmetic

```
center_height_in = furniture_top_in + gap_in + art_height_in / 2   (furniture rule)
center_height_in = 57                                              (museum rule)
drift_in         = center_height_in − 57
art_w_min_in     = furniture_width_in × 2 / 3
```

Every row says which rule binds. The drift column exists so a reader can see how far a furniture rule departs from eye level instead of being told one number.

---

# Dataset 17 — Doorway, stair and corridor clearance (`data/doorway-stair-clearance.csv`)

## `published_standard` — openings and runs (12 rows)

**Source:** ADA 2010 Standards for Accessible Design: a 32 in minimum clear door opening and a 36 in accessible route (<https://www.ada.gov/law-and-regs/design-standards/>). International Residential Code: R311.2 requires a 32 in clear egress opening, R311.6 a 36 in hallway, R311.7.1 a 36 in stair width. The 80 in door height is the standard interior door.

## Arithmetic

```
passable_width_in  = min(item_w_in, item_d_in)   (upright: item_w, sideways: item_d, rolled: coil diameter)
passable_height_in = the remaining dimension
width_margin_in    = passable_width_in  − opening_width_in
height_margin_in   = passable_height_in − opening_height_in
turn_margin_in     = corridor_width_in  − item_d_in        (stair rows only)
blocked_by         = width / height / both / none, from the sign of the two margins
verdict            = blocked if either margin is negative; tight if either margin is 0; else passes
```

The carry mode decides which section of the item meets the frame, and that is the whole point of the dataset: a sofa turned on its side presents its depth, a rolled mattress presents its coil diameter. A margin of exactly 0 in is graded `tight` rather than `passes`, because it means the item touches both stops. The generator asserts the passable dimension really is the smaller of the two candidates and that the verdict agrees with the margins.

---

# Dataset 18 — Bar stool and counter height (`data/bar-stool-height.csv`)

## `published_standard` — surface heights and seat gaps (8 rows)

**Source:** standard millwork heights in US residential practice: 30 in dining table, 36 in kitchen counter, 42 in bar counter, with the seat 10-12 in below the surface it serves and a footrest 8-10 in below the seat.

## `reewii_standard` — the tie-breaker and the mismatched rows (5 rows)

Ours: the 11 in midpoint of the 10-12 in gap is used where a row could go either way, the footrest is fixed at 9 in below the seat so rows stay comparable, and three rows deliberately pair a stool with the wrong surface (B11, B12, B13) so the failure mode is in the data rather than only in prose.

## Arithmetic

```
actual_gap_in      = counter_height_in − seat_height_in
verdict            = correct if 10 ≤ gap ≤ 12; seat_too_low if gap > 12; seat_too_high if gap < 10
footrest_height_in = seat_height_in − 9
knee_clearance_in  = counter_height_in − 4        (countertop thickness)
```

Rows B11-B13 are real purchase errors: a 26 in stool under a 42 in bar leaves 16 in, a 30 in stool under a 36 in counter leaves 6 in. They exist so a reader can check their own stool against the failure case, not only against the correct one.

---

# Dataset 19 — Bedroom circulation (`data/bedroom-circulation.csv`)
## `published_standard` — mattress sizes and aisles (15 rows)

**Source:** US bedding sizes (twin 38x75, full 54x75, queen 60x80, king 76x80, cal king 72x84 in) and accessible-route guidance: ADA 2010 Standards 305.3 requires a 36 in route where the room is on an accessible route, while residential practice accepts a 24 in passage where it is not.

## Arithmetic

```
need_room_w_in = bed_w_in + 2 × side_aisle_in      (one aisle dropped where the bed stands against a wall)
need_room_l_in = bed_l_in + foot_aisle_in
slack_w_in     = room_w_in − need_room_w_in
slack_l_in     = room_l_in − need_room_l_in
binding_dimension = the axis with the smaller slack
verdict        = fits if both slacks ≥ 0; else the axis that runs out
```

The binding dimension is the column worth reading: a 10 x 10 ft room fails a queen on width before it fails on length, and widening the room is the only fix that works.

---

# Dataset 20 — Bathroom vanity clearance (`data/bathroom-vanity-clearance.csv`)

## `published_standard` — clear floor, turning circle, knee room (7 rows)

**Source:** ADA 2010 Standards: 305.3 clear floor space of 30 x 48 in, 304.3.1 a turning space of a 60 in diameter circle, 604.6 knee and toe clearance 27 in above the floor, 606.3 lavatory rim at 34 in maximum.

## `reewii_standard` — the residential floor and the door swing (3 rows)

Ours: the 24 in residential passage is the floor where the bathroom is not on an accessible route, and the door swing is subtracted from the front space rather than ignored, because that is the number that decides whether the room works.

## Arithmetic

```
front_space_in     = room_d_in − vanity_d_in
front_clear_in     = front_space_in − door_swing_in
turning_diameter_in = min(room_w_in, room_d_in) − vanity_d_in
knee_height_in     = 34 − 7                       (rim height less the apron)
verdict            = works if front_clear ≥ 48 and turning ≥ 60
                     works_without_turning_circle if front_clear ≥ 48 only
                     blocked_by_door_swing if front_clear < 48
```

Knee clearance is reported so a row can be checked against ADA even where the room is not on an accessible route: the clear floor space and the knee height are separate requirements and a vanity can pass one while failing the other.

---

# Dataset 21 — Crib placement and clearance (`data/crib-clearance.csv`)

## `published_standard` — the entrapment band and the hazard list (9 rows)

**Source:** CPSC crib safety guidance (16 CFR 1219/1220): the clearance between a crib and an adjacent wall or furniture must not fall in the 2-9 in band, where a child's head passes and the shoulders do not (<https://www.cpsc.gov/Safety-Education/Safety-Education-Centers/Crib-Safety-Information-Center>). AAP safe sleep guidance keeps a crib away from window cords, radiators and wall decor (<https://www.healthychildren.org/English/ages-stages/baby/sleep/Pages/A-Parents-Guide-to-Safe-Sleep.aspx>).

## `reewii_standard` — the adult aisle and the pull-out case (4 rows)

Ours: 36 in of standing space at the crib side, 24 in where the room is tight, and the 18 in pull-out distance that clears the entrapment band and creates a fall hazard instead.

## Arithmetic

```
gap_band       = flush (0) / under_2 / in_2_9 / over_9
entrapment     = gap_band == in_2_9
need_room_w_in = crib_w_in + wall_gap_in + side_aisle_in
need_room_l_in = crib_l_in + 36
verdict        = unsafe if entrapment or hazard_class != none
                 else does_not_fit if either slack < 0
                 else tight if side_aisle_in < 36 else safe
```

The band is inclusive at 9 in, which is the detail most placements miss: 9 in is still entrapment, 10 in is not. A safe row carrying a hazard label (window cords, radiator, wall decor, door swing) fails the build, so the dataset cannot grade a dangerous spot safe on arithmetic alone.

---

# Dataset 22 — Dining chair pull-out (`data/dining-chair-pullout.csv`)

## `published_standard` — the route behind the chair (2 rows)

**Source:** ADA 2010 Standards 305.3, a 36 in clear accessible route, used as the width a person needs behind a seated diner.

## `reewii_standard` — pull-out and the seating-plus-passing figure (12 rows)

Ours: 30 in of pull-out to clear the table edge and sit, 24 in as the point where one person can still edge past, and 60 in from table edge to wall as the figure that gives both seating and passing.

## Arithmetic

```
clear_behind_chair_in = table_edge_to_wall_in − 30
verdict = no_pullout        if clear < 0
        = tight_seat        if no pass needed and clear < 20
        = seats_comfortably if no pass needed and clear >= 20
        = blocks_the_pass   if pass needed and clear < 24
        = walkable          if 24 <= clear < 36
        = passes            if clear >= 36
gap_to_full_60_in = table_edge_to_wall_in − 60
```

The two needs are sequential, not shared, so they add: 30 in of chair plus 36 in of route is 66 in, and the 60 in figure everyone quotes leaves 30 in behind the chair - walkable, not accessible.

---

# Dataset 23 — Closet aisle width (`data/closet-aisle.csv`)

## `published_standard` — route and hang depth (11 rows)

**Source:** ADA 2010 Standards 305.3 (36 in clear route) plus closet industry hang depths: 24 in for suits and long garments, 18 in for shirts, 12 in for a sloped shoe shelf.

## `reewii_standard` — the facing-rail rule and the floor (4 rows)

Ours: 42 in between facing rails as the point where a person can bend down, 30 in as the floor where one person uses the closet and nobody passes.

## Arithmetic

```
need_width_in  = hang_left_in + hang_right_in + aisle_in
slack_in       = room_width_in − need_width_in
aisle_required = 42 if both sides hang, else 36
verdict = does_not_fit if slack < 0
        = works        if aisle >= aisle_required
        = tight        if aisle >= 30
        = blocked      if aisle < 30
```

The clothes hang into the room, so the aisle is measured between garments, not between walls: two 24 in rails plus a 42 in aisle is 90 in of wall, and a 72 in closet cannot take two rails at all.

---

# Dataset 24 — Laundry appliance clearance (`data/laundry-clearance.csv`)

## `published_standard` — installation clearances (10 rows)

**Source:** front-load washer and dryer installation guidance: 27 in width, 30 in depth, 6 in of rear clearance for supply and drain connections, 1 in of side clearance, 36 in of front space for the door. ADA 2010 Standards 305.3 for the 36 in route where the room is accessible.

## `reewii_standard` — the working floor thresholds (3 rows)

Ours: 24 in of front space as the working floor where the door swings flat against the wall, and 30 in where a person must squat to load without stepping back.

## Arithmetic

```
need_w_in = units × unit_w_in + side_gap_in × (units + 1)
need_d_in = unit_d_in + rear_gap_in + front_space_in
slack_w_in = alcove_w_in − need_w_in
slack_d_in = alcove_d_in − need_d_in
verdict = too_narrow / too_shallow / both       by the sign of the slacks
        = no_working_floor if front_space_in < 24
        = tight_front      if front_space_in < 36
        = fits             otherwise
door_clear_in = front_space_in − 24
```

Depth is the dimension that fails in practice: a 66 in alcove is 6 in short of the 72 in a front-load pair needs, and no amount of extra width fixes it.

---

# Change log

| Version | Date | Change |
| --- | --- | --- |
| 1.0.0 | 2026-12-15 | Furniture clearances: first release, 23 rows (8 code, 2 standard_body, 13 reewii_standard) |
| 1.0.0 | 2026-12-15 | Mattress sizes: first release, 9 rows (8 industry_standard, plus room-fit columns) |
| 1.0.0 | 2026-12-15 | Sofa seats and room fit: first release, 10 rows (9 industry_standard, 1 reewii_standard for the sectional, plus wall/floor columns) |
| 1.0.0 | 2026-12-15 | Dining table seats and room fit: first release, 12 rows (12 industry_standard, plus pull-out and walkway columns) |
| 1.0.0 | 2026-12-15 | Wardrobe and closet depth: first release, 12 rows (11 industry_standard, 1 reewii_standard for the drawer run, plus footprint and aisle columns) |
| 1.0.0 | 2026-12-15 | Rug size by room: first release, 14 rows across four clearance rules (4 living, 4 dining, 4 bedroom, 2 hallway), with minimum rectangle and chosen standard size derived per row |
| 1.0.0 | 2026-12-15 | Coffee table size by seating: first release, 10 rows (6 furniture_guidance, 4 reewii_standard for deep seating), with length range, height band and floor cost derived per row |
| 1.0.0 | 2026-12-15 | TV size and viewing distance: first release, 8 rows (8 published_standard), with frame width, three viewing-angle distances, room depth and mount height derived per row |
| 1.0.0 | 2026-12-15 | Kitchen island aisle: first release, 8 rows |
| 1.0.0 | 2026-12-15 | Desk & chair clearance: first release, 7 rows |
| 1.0.0 | 2026-12-15 | Bookshelf depth: first release, 5 rows |
| 1.0.0 | 2026-12-15 | Curtain rod & panel: first release, 9 rows |
| 1.0.0 | 2026-12-15 | Dresser clearance: first release, 7 rows |
| 1.0.0 | 2026-12-15 | Nightstand height: first release, 6 rows |
| 1.0.0 | 2026-12-15 | Sideboard depth: first release, 6 rows |
| 1.0.0 | 2026-12-15 | Wall art hanging height: first release, 6 rows |
| 1.0.0 | 2026-12-16 | Doorway, stair and corridor clearance: first release, 12 rows (12 published_standard for the opening, with the carry-mode rule as an editorial column) |
| 1.0.0 | 2026-12-16 | Bar stool and counter height: first release, 13 rows (8 published_standard for surface heights and gaps, 5 reewii_standard including three mismatched pairs) |
| 1.0.0 | 2026-12-16 | Bedroom circulation: first release, 12 rows (12 published_standard: mattress sizes plus the 36 in route and 24 in residential passage) |
| 1.0.0 | 2026-12-16 | Bathroom vanity clearance: first release, 10 rows (7 published_standard, 3 reewii_standard for the residential floor and the door swing) |
| 1.0.0 | 2026-12-16 | Crib placement and clearance: first release, 13 rows (9 published_standard for the 2-9 in entrapment band and the hazard list, 4 reewii_standard for the adult aisle and the pull-out case) |
| 1.0.0 | 2026-12-16 | Dining chair pull-out: first release, 14 rows (2 published_standard for the 36 in route, 12 reewii_standard for the 30 in pull-out and the 60 in seating-plus-passing figure) |
| 1.0.0 | 2026-12-16 | Closet aisle width: first release, 15 rows (11 published_standard for the route and hang depths, 4 reewii_standard for the 42 in facing-rail rule) |
| 1.0.0 | 2026-12-16 | Laundry appliance clearance: first release, 13 rows (10 published_standard for installation clearances, 3 reewii_standard for the working-floor thresholds) |
| 1.0.0 | 2026-12-27 | Sectional sofa depth: first release, 14 rows (14 industry_standard for the seat, back and chaise depth bands; the 14-18 in coffee-table gap and 28-36 in walkway come from the ReeWii editorial rule carried in fit_rule_source) |
| 1.0.0 | 2026-12-27 | Bunk bed clearance: first release, 14 rows (5 standard_body against 16 CFR 1213 for the 5 in guardrail, the ladder and the 3.5-9 in entrapment band; 9 industry_standard for the 27-30 in bunk gap and the 30-36 in ceiling gap) |
| 1.0.0 | 2026-12-27 | Outdoor cover size: first release, 16 rows (16 industry_standard for the 1-2 in slack-per-side fit rule, the 2 in drop and the 6 in loose limit published by US cover makers) |
