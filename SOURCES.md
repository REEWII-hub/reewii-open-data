# Sources and licensing

Every row in `data/furniture-clearances.csv` is traceable to one of three origins.
This file records what each origin means, what license applies to it, and what we are allowed to publish.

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

## 3. `reewii_standard` — our own editorial standard

**Source:** ReeWii editorial standard v1.0, compiled by our own team.
No third-party document is copied. No `source_url` is given because the source is us.

**Status:** original content, published by us under CC BY 4.0.

These rows are our recommendation for ordinary residential rooms — the distance people actually
need to walk, sit, pull out a drawer and get into bed. They are **not** legal requirements and
must never be labeled as such. If you disagree with a number, open an issue with the measurement
that contradicts it and we will revise the row and bump the version.

## What we deliberately do not include

- **Paid standards bodies.** ANSI/BIFMA (furniture testing) and NKBA (kitchen and bath guidelines)
  publish copyrighted tables. We do not reproduce them. Where a customer asks for those numbers,
  link to the standard, do not copy the table.
- **Manufacturer catalogs.** Product dimensions change without notice and the catalogs are
  copyrighted. Per-product measurements belong in our own product metafields, not in this dataset.
- **Price data.** Out of scope for this dataset by design.

## Change log

| Version | Date | Change |
| --- | --- | --- |
| 1.0.0 | 2026-12-15 | First release: 23 rows (8 code, 2 standard_body, 13 reewii_standard) |
