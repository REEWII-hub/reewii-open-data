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

# Change log

| Version | Date | Change |
| --- | --- | --- |
| 1.0.0 | 2026-12-15 | Furniture clearances: first release, 23 rows (8 code, 2 standard_body, 13 reewii_standard) |
| 1.0.0 | 2026-12-15 | Mattress sizes: first release, 9 rows (8 industry_standard, plus room-fit columns) |
