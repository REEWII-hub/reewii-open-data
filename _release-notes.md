Twenty-four datasets, 275 rows. This release completes the series at 24: the sixteen layout datasets, four opening-and-placement datasets, and four room-planning datasets covering the questions a shopper asks before and after choosing a size. Every earlier dataset keeps its row ids, version and verification date.

| # | Dataset | Page | Rows |
| --- | --- | --- | --- |
| 17 | Doorway, stair & corridor clearance | https://reewii.com/pages/doorway-stair-clearance | 12 |
| 18 | Bar stool & counter height | https://reewii.com/pages/bar-stool-height | 13 |
| 19 | Bedroom circulation | https://reewii.com/pages/bedroom-circulation | 15 |
| 20 | Bathroom vanity clearance | https://reewii.com/pages/bathroom-vanity-clearance | 10 |
| 21 | Crib placement & clearance | https://reewii.com/pages/crib-clearance | 13 |
| 22 | Dining chair pull-out | https://reewii.com/pages/dining-chair-pullout | 14 |
| 23 | Closet aisle width | https://reewii.com/pages/closet-aisle | 15 |
| 24 | Laundry appliance clearance | https://reewii.com/pages/laundry-clearance | 13 |

## What is new in the data

Each of the eight new datasets carries at least one number the usual clearance table omits, and most of them carry the failure case rather than only the correct one.

Doorway clearance has a height column: an 84 in wardrobe clears a 32 in door on width and fails against the 80 in door height (D08). Vanity clearance subtracts the door swing, so a 5 x 8 ft bath comes up 3 in short despite measuring fine (V01-V03). Bar stool height ships three deliberately wrong pairs next to the ten correct ones (B11-B13). Crib clearance carries the 2-9 in entrapment band as a band, inclusive at 9, plus four hazards that no tape measure sees - window cords, a radiator, wall decor and a door swing (C02, C03, C07-C10).

Dining chair pull-out separates sitting from passing: 30 in to pull the chair out, 66 in to satisfy a 36 in route behind it, with the 60 in figure everyone quotes landing in between as walkable (P09, P14). Closet aisle width measures between the garments rather than between the walls, which is why a 72 in closet cannot take two rails (K14). Laundry clearance carries the 6 in hose box separately from the working floor, so a 66 in deep alcove is visibly 6 in short rather than mysteriously unusable (L04, L07). Bedroom circulation adds two failure rows and a positive control in the same 10 x 10 ft room (R13-R15).

## Breaking changes

None. No row id was reused or renumbered across the eight new datasets or the sixteen earlier ones.

## How to cite

`CITATION.cff` is at 2.2.0. Cite the version you used: the row ids are stable, but the source links and verification dates move.

## Licence

CC BY 4.0 for the data files. Attribute "ReeWii Open Data, reewii.com" with a link to this repository.
