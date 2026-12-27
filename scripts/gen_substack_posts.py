# -*- coding: utf-8 -*-
"""Generate head/tail text files for the four remaining Substack topic posts."""
import io, os

OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"

PUB = """ABOUT THE PUBLISHER

ReeWii Open Data is published by TREELEN INTERNATIONAL LIMITED, 33 Mong Kok Road, Mong Kok, Kowloon, Hong Kong. The company sells home furniture and derives these fit numbers from real product specifications and room plans, then publishes them openly so a buyer can check a fit before ordering.

The full set of 24 tables, the field dictionaries and every mirror are at https://reewii.com/pages/open-data. Archived copy for citation: DOI 10.5281/zenodo.25290889.
"""

POSTS = [
    {
        "id": "3",
        "title": "Living Room Dimensions That Decide a Layout",
        "sub": "Sofa, rug and TV numbers from ReeWii Open Data, free to use under CC BY 4.0.",
        "head": """Most living rooms get laid out backwards: the sofa goes against the longest wall, then the rug and the TV have to fit around it. Doing it the other way - rug first, then viewing distance, then sofa - avoids the two most common failures, a rug that floats in the middle of the floor and a screen that sits too far from the couch.

ReeWii Open Data publishes the numbers behind those decisions as 24 free tables, all released under CC BY 4.0 and all readable as plain HTML. These are the six that decide a living room.

SIX TABLES FOR A LIVING ROOM
""",
        "links": [
            ("sofa-sizes", "Sofa Seat & Room Fit"),
            ("coffee-table-sizes", "Coffee Table Size & Room Fit"),
            ("rug-sizes", "Rug Size & Room Fit"),
            ("tv-size-viewing-distance", "TV Size & Viewing Distance"),
            ("wall-art-hanging-height", "Wall Art Hanging Height"),
            ("bookshelf-depth-sizes", "Bookshelf Depth"),
            ("open-data", "ReeWii Open Data Directory"),
        ],
        "why": """WHY THESE SIX

The sofa table covers seat depth, seat height and the gap a sofa needs from the wall, which is the difference between a room that feels generous and one that feels tight without anyone being able to say why. Coffee table size is set by the sofa rather than by taste: a table roughly half the sofa length, sitting 14 to 18 inches away, keeps both reachable. Rug size decides whether the room reads as one space or as furniture parked on bare floor. TV size and viewing distance decide whether people lean forward all evening, wall art height is a comfort detail most people miss by a few inches, and bookshelf depth matters because a 12 inch shelf holds a novel but not an art book.
""",
    },
    {
        "id": "4",
        "title": "Dining Room Fit: Table, Chair and Walkway Sizes",
        "sub": "How many seats fit, and how much room a chair needs to pull out, from ReeWii Open Data.",
        "head": """Dining rooms fail in one specific way: the table fits, but the chairs do not pull out. Someone stands up, hits the wall behind them, and the whole room has to be rearranged. The number that decides this is the pull-out space behind a chair, and it is rarely the number anyone checks before buying.

ReeWii Open Data publishes these dimensions as 24 free tables under CC BY 4.0. Here are the six that decide a dining room.

SIX TABLES FOR A DINING ROOM
""",
        "links": [
            ("dining-table-sizes", "Dining Table Seat & Room Fit"),
            ("dining-chair-pullout", "Dining Chair Pull-Out"),
            ("sideboard-depth", "Sideboard Depth"),
            ("bar-stool-height", "Bar Stool & Counter Height"),
            ("doorway-stair-clearance", "Doorway, Stair & Corridor Clearance"),
            ("furniture-clearance-dimensions", "Furniture Clearance & Dimension"),
            ("open-data", "ReeWii Open Data Directory"),
        ],
        "why": """WHY THESE SIX

Dining table size is usually chosen by seat count, but the table's own footprint sets the room: a 72 inch table seats six comfortably and still needs a room about 12 feet wide to leave 36 inches of walkway. Dining chair pull-out is the make-or-break number - roughly 30 to 36 inches behind the chair if people walk behind it, less when a wall is right there. Sideboard depth is decided by what it has to serve and how much floor it can afford to take. Bar stool height only matters if the table doubles as a counter, and doorway plus stair clearance is what gets the table into the room in the first place. Furniture clearance ties them together with the base walkway minimums.
""",
    },
    {
        "id": "5",
        "title": "Kitchen Aisle, Island and Laundry Clearances",
        "sub": "The working clearances behind a kitchen layout, from ReeWii Open Data under CC BY 4.0.",
        "head": """A kitchen can have beautiful cabinets and still be unpleasant, because the aisles are six inches too narrow. Two people cannot pass, the dishwasher door blocks the walkway, and every meal becomes a choreography problem. None of that is a taste question - it is clearance.

ReeWii Open Data publishes the clearance numbers as 24 free tables under CC BY 4.0. These six cover the working parts of a kitchen and the rooms that feed it.

SIX TABLES FOR A KITCHEN
""",
        "links": [
            ("kitchen-island-aisle-width", "Kitchen Island Aisle"),
            ("bar-stool-height", "Bar Stool & Counter Height"),
            ("laundry-clearance", "Laundry Appliance Clearance"),
            ("doorway-stair-clearance", "Doorway, Stair & Corridor Clearance"),
            ("furniture-clearance-dimensions", "Furniture Clearance & Dimension"),
            ("closet-depth-sizes", "Wardrobe & Closet Depth"),
            ("open-data", "ReeWii Open Data Directory"),
        ],
        "why": """WHY THESE SIX

Kitchen island aisle is the single most consequential number in a kitchen: about 42 inches for one cook, 48 when two people work at once, and more if there is seating on the island side. Bar stool height has to match the counter overhang or knees hit the underside. Laundry clearance covers washer and dryer doors plus service access, which is why a laundry closet is always deeper than it looks on a plan. Doorway and stair clearance decides what appliance can physically arrive, furniture clearance supplies the base walkway minimums, and closet depth matters for the pantry and broom storage that usually gets planned last.
""",
    },
    {
        "id": "6",
        "title": "Bathroom and Closet Clearances People Skip",
        "sub": "Vanity, closet aisle and curtain numbers from ReeWii Open Data, free under CC BY 4.0.",
        "head": """Bathrooms and closets are the two rooms where clearance gets skipped in planning, because both are small and both are expected to be tight. The result is a vanity door that hits the shower, a closet aisle too narrow to stand in front of the rail, and curtains that hang either too low or too short to cover the window.

ReeWii Open Data publishes these dimensions as 24 free tables under CC BY 4.0. These six cover the tight rooms.

SIX TABLES FOR TIGHT ROOMS
""",
        "links": [
            ("bathroom-vanity-clearance", "Bathroom Vanity Clearance"),
            ("closet-aisle", "Closet Aisle Width"),
            ("closet-depth-sizes", "Wardrobe & Closet Depth"),
            ("doorway-stair-clearance", "Doorway, Stair & Corridor Clearance"),
            ("dresser-clearance", "Dresser Clearance"),
            ("curtain-rod-length", "Curtain Rod & Panel"),
            ("open-data", "ReeWii Open Data Directory"),
        ],
        "why": """WHY THESE SIX

Bathroom vanity clearance is a compound number: vanity depth, the floor space in front of it, and the swing of any door that opens into that space. Closet aisle width decides whether a reach-in wardrobe works at all - under about 24 inches people stand sideways to use it. Closet depth is the other half of the same question, since hanging clothes need roughly 24 inches and a walk-in rail needs more. Doorway and stair clearance covers the tight turns into both rooms, dresser clearance applies the same pull-out logic in a bedroom, and curtain rod length is the detail that makes a small bathroom window look deliberate instead of improvised.
""",
    },
]

def write(name, text):
    p = os.path.join(OUT, name)
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text if text.endswith("\n") else text + "\n")
    body = open(p, encoding="utf-8").read()
    non = [c for c in body if ord(c) > 127]
    print("%-34s bytes=%5d non_ascii=%d" % (name, os.path.getsize(p), len(non)))

for p in POSTS:
    write("substack_post%s_head.txt" % p["id"], p["head"])
    write("substack_post%s_tail.txt" % p["id"], p["why"] + "\n" + PUB)
    print("   title=%s (%d chars) | links=%d" % (p["title"], len(p["title"]), len(p["links"])))
