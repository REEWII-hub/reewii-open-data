24 tables and 275 rows covering US furniture dimensions and the clearance each piece needs once it is used, not just when it is closed.

## Why it is different

Most furniture size charts stop at the product. These tables carry the consequence: the drawer that opens, the chair that pulls out, the island that needs an aisle on both sides. Inputs and results are separate columns, so the arithmetic can be re-run.

Every row is tagged `published_standard`, `industry_standard`, `code` (ADA 2010, Fair Housing Act), or `reewii_standard` - our own constants, labelled as ours.

## Tables

| Dataset | Rows | Blurb |
| --- | --- | --- |
| Furniture Clearance & Dimension | 23 | Wall, walkway and door clearances for the twenty-three furniture types that appear in US floor plans. |
| Mattress Size & Room Fit | 9 | Mattress dimensions by size, the frame each needs, and the floor a bed actually takes. |
| Sofa Seat & Room Fit | 10 | Sofa length by seat count, with the wall and floor each one consumes. |
| Dining Table Seat & Room Fit | 12 | Table size by seating, plus the chair pull-out and passage behind it. |
| Wardrobe & Closet Depth | 12 | Closet depth by what hangs inside it, with the aisle outside. |
| Rug Size & Room Fit | 14 | Rug sizes by room, and the reveal each leaves at the wall. |
| Coffee Table Size & Room Fit | 10 | Coffee table length and height relative to the sofa, and the walkway around it. |
| TV Size & Viewing Distance | 8 | Screen size to viewing distance and mounting height. |
| Kitchen Island Aisle | 10 | How much kitchen width an island costs, including seating overhang and open appliance doors. |
| Desk & Chair Clearance | 8 | The floor a desk costs once the chair pulls out and someone walks behind. |
| Bookshelf Depth | 10 | Shelf depth by what stands on the shelf, and the depth nobody uses. |
| Curtain Rod & Panel | 9 | Rod length and panel width by window width, with the ceiling check. |
| Dresser Clearance | 8 | Dresser footprint with the drawer open, not closed. |
| Nightstand Height | 9 | Nightstand height as a band against the mattress surface, by bed and mattress type. |
| Sideboard Depth | 8 | A sixteen-inch case and the eighty-eight inches of floor it needs. |
| Wall Art Hanging Height | 10 | Hanging height from two rules at once: the museum centre and the furniture gap. |
| Doorway, Stair & Corridor Clearance | 12 | Door, stair and corridor clearances, including whether a rolled mattress actually passes the door. |
| Bar Stool & Counter Height | 13 | Seat height against counter height, with the mismatched pairs that leave a stool unusable. |
| Bedroom Circulation & Aisle | 15 | The walkway a bedroom keeps once the bed, dresser and closet doors are all in use. |
| Bathroom Vanity Clearance | 10 | Vanity, door swing and toilet in one small bathroom, and the inches left over. |
| Crib Placement and Clearance | 13 | Crib placement against walls and furniture, with the CPSC gap band that turns a fix into a fall hazard. |
| Dining Chair Pull-Out | 14 | The pull-out behind a dining chair and the passage left once someone sits down. |
| Laundry Appliance Clearance | 13 | Washer and dryer doors, the working floor in front of them, and closets too shallow to take both. |
| Closet Aisle Width | 15 | The aisle a closet needs in front of it, by door type and depth of what hangs inside. |

## Columns

`id` (stable row id), the input dimensions the row was computed from, the result column(s), `clearance_standard` (which rule the number comes from), `source_type`, `source_url`, `last_verified`.

## Licence

CC BY 4.0 - attribute "ReeWii Open Data, reewii.com". Landing page with field dictionaries and worked examples: https://reewii.com/pages/open-data

## Same data elsewhere

- Zenodo (archival, DOI 10.5281/zenodo.25243603): https://doi.org/10.5281/zenodo.25243603
- Hugging Face (one config per table): https://huggingface.co/datasets/reewii/reewii-open-data
- GitHub (source of truth, validator, changelog): https://github.com/REEWII-hub/reewii-open-data

Source: https://github.com/REEWII-hub/reewii-open-data
