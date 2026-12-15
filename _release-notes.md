Sixteen datasets, 170 rows. This release doubles the repository: the original eight datasets stay unchanged, and eight new ones cover the layout questions that come right after a size is chosen.

| # | Dataset | Page | Rows |
| --- | --- | --- | --- |
| 9 | Kitchen island aisle | https://reewii.com/pages/kitchen-island-aisle-width | 10 |
| 10 | Desk & chair clearance | https://reewii.com/pages/desk-chair-clearance | 8 |
| 11 | Bookshelf depth | https://reewii.com/pages/bookshelf-depth-sizes | 10 |
| 12 | Curtain rod & panel | https://reewii.com/pages/curtain-rod-length | 9 |
| 13 | Dresser clearance | https://reewii.com/pages/dresser-clearance | 8 |
| 14 | Nightstand height | https://reewii.com/pages/nightstand-height | 9 |
| 15 | Sideboard depth | https://reewii.com/pages/sideboard-depth | 8 |
| 16 | Wall art hanging height | https://reewii.com/pages/wall-art-hanging-height | 10 |

## What is new in the data

Each dataset carries a stable row id (`K03`, `D05`, `B07`, `R02`, `S04`, `N06`, `C03`, `A08`), the inputs it was computed from, the result, and a named clearance standard. Inputs and results are in separate columns so the arithmetic can be re-run, not just the answer copied.

The eight new sets extend the tagging scheme to kitchen planning, desk ergonomics and gallery hanging: `published_standard` covers NKBA aisle figures, published desk depth, book trim widths, curtain sizing, bedroom passage, mattress thickness, dining-room guidance and hanging height; `reewii_standard` labels every constant we added ourselves (seat depth behind an overhang, hand clearance in front of an open drawer, the 2 in nightstand band).

## How to cite

`CITATION.cff` is at 2.0.0. Cite the version you used: the row ids are stable, but the source links and verification dates move.

## Licence

CC BY 4.0 for the data files. Attribute "ReeWii Open Data, reewii.com" with a link to this repository.
