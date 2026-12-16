Twenty datasets, 220 rows. This release adds four datasets covering the questions that come before and around a purchase: whether the piece gets through the door, what seat height the counter wants, how much room the bed really needs, and what a swinging bathroom door takes back. The previous sixteen sit unchanged underneath.

| # | Dataset | Page | Rows |
| --- | --- | --- | --- |
| 17 | Doorway, stair & corridor clearance | https://reewii.com/pages/doorway-stair-clearance | 12 |
| 18 | Bar stool & counter height | https://reewii.com/pages/bar-stool-height | 13 |
| 19 | Bedroom circulation | https://reewii.com/pages/bedroom-circulation | 15 |
| 20 | Bathroom vanity clearance | https://reewii.com/pages/bathroom-vanity-clearance | 10 |

## What is new in the data

Two of the four carry a dimension the usual clearance table leaves out. Doorway clearance has a height column: an 84 in wardrobe clears a 32 in door on width at 24 in of depth and then fails against the 80 in door height, and a width-only table would have called that move a success (row D08). Vanity clearance subtracts the door swing from the front space, because a 30 in door swing turns a 75 in front space into 45 in, which is short of the 48 in clear floor requirement (rows V01-V03).

Bar stool height ships three deliberately wrong pairs (B11-B13) next to the ten correct ones: a 26 in stool under a 42 in bar leaves 16 in of gap, a 30 in stool under a 36 in counter leaves 6 in. The failure case is in the data so a reader can check their own stool against it, not only against the correct row.

Bedroom circulation carries a binding dimension per row, and two rows where the answer is no: a king in a 10 x 10 ft room is 4 in short on width and a queen with 36 in aisles is 12 in short (R13, R14), while a full in the same 10 x 10 ft room fits with 24 in aisles at 18 in to spare (R15). The failure case is in the data, not only in the prose.

## Breaking changes

None. No row id was reused or renumbered, and the sixteen earlier datasets keep their row ids, versions and verification dates.

## How to cite

`CITATION.cff` is at 2.1.0. Cite the version you used: the row ids are stable, but the source links and verification dates move.

## Licence

CC BY 4.0 for the data files. Attribute "ReeWii Open Data, reewii.com" with a link to this repository.
