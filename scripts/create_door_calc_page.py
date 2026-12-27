# -*- coding: utf-8 -*-
"""Create the Doorway & Stair Fit Calculator page (templateSuffix=calc2) + SEO/FAQ metafields."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

HANDLE = "doorway-fit-calculator"
TITLE = "Doorway Fit Calculator"
BODY = (
    "<p>Will the sofa, wardrobe or bed frame clear the tightest door on the route, and does the stair "
    "turn have enough room? Enter the three dimensions of the piece, the clear door opening and the "
    "stair, and this calculator returns a pass or fail, the narrowest door that still clears it, what a "
    "corner tilt buys you, and the clear circle a 90° turn actually needs.</p>"
    "<p>All figures are inches and US retail sizing. The underlying doorway and stair rows are published "
    "as part of ReeWii Open Data; the calculator adds two things that dataset deliberately leaves out — "
    "the rotation sweep inside the opening, and the pivot circle for a turn on the stairs.</p>"
)
TITLE_TAG = "Doorway Fit Calculator: Will It Clear the Door and Stairs? | ReeWii"
DESC_TAG = ("Check whether a sofa, wardrobe or bed frame fits through your door and around the stair turn. "
            "Get the narrowest door that clears it and the landing depth a 90-degree turn needs.")
FAQ_HEADING = "Doorway and stair questions"
FAQ = [
    {"q": "How wide a door does a sofa need?",
     "a": "As wide as the sofa's depth. A three-seat sofa runs about 36 in deep, so it needs a 36 in clear opening; carrying it on its side only helps when the depth clears the width first."},
    {"q": "Will a sofa fit through a 32-inch door?",
     "a": "Only if the sofa presents a face of 32 in or less at the frame. A 36 in deep frame misses a 32 in opening by 4 in once the frame allowance is counted, and rotating it in the room does not change the shadow it casts at the door. Drop arms, low backs and modular pieces are how those moves get done."},
    {"q": "Does tilting a sofa help it get through a narrow door?",
     "a": "It can, but only when height rather than width is the binding number, and the saving is small. A tilt never lets a 36 in face through an opening narrower than 32 in, because the smallest shadow the item can cast is its smaller side."},
    {"q": "How much room does a 90-degree turn on the stairs need?",
     "a": "A rigid rectangle rotating a quarter turn sweeps a circle as wide as its diagonal, about 91 in for an 84 in by 36 in sofa. That clear area has to be supplied by a landing; a straight 36 in run only has to beat the door the piece came through."},
    {"q": "What is the standard interior door height?",
     "a": "80 in in US residential construction, which is why an 84 in tall wardrobe fails on height however wide the opening is. Measure clear height at the frame, not the door slab."},
    {"q": "How do I measure a clear door opening?",
     "a": "Measure between the jamb faces — the narrowest point the piece has to pass — and exclude casing, trim and the thickness of the door slab. A 30 in nominal door usually measures 29 to 29.5 in clear; a nominal 32 in door measures about 31.5 in."},
    {"q": "Are these numbers building-code clearances?",
     "a": "No. They are ReeWii editorial geometry for furniture moves. Egress and accessibility requirements are different: IRC R311.2 calls for a 32 in clear egress door, R311.6 a 36 in hallway and R311.7.1 a 36 in stair, and ADA sets a 32 in clear opening with a 36 in accessible route."},
]

Q1 = """
mutation($page: PageCreateInput!) {
  pageCreate(page: $page) {
    page { id handle title templateSuffix }
    userErrors { field message }
  }
}"""

Q2 = """
mutation($values: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $values) { metafields { id namespace key } userErrors { field message } }
}"""

pages = gql("query { pages(first: 250) { nodes { handle id } } }")["pages"]["nodes"]
existing = [p for p in pages if p["handle"] == HANDLE]
if existing:
    print("page already exists:", existing[0]["id"])
    pid = existing[0]["id"]
else:
    d = gql(Q1, {"page": {"title": TITLE, "handle": HANDLE, "body": BODY,
                          "templateSuffix": "calc2", "isPublished": True}})["pageCreate"]
    print("create userErrors:", d["userErrors"])
    if d["userErrors"]:
        raise SystemExit(1)
    pid = d["page"]["id"]
    print("created:", pid)

vals = [
    {"ownerId": pid, "namespace": "global", "key": "title_tag", "type": "single_line_text_field", "value": TITLE_TAG},
    {"ownerId": pid, "namespace": "global", "key": "description_tag", "type": "single_line_text_field", "value": DESC_TAG},
    {"ownerId": pid, "namespace": "custom", "key": "faq_heading", "type": "single_line_text_field", "value": FAQ_HEADING},
    {"ownerId": pid, "namespace": "custom", "key": "faq_json", "type": "json", "value": json.dumps(FAQ, ensure_ascii=False)},
]
d = gql(Q2, {"values": vals})["metafieldsSet"]
print("metafields userErrors:", d["userErrors"])
for m in d["metafields"]:
    print("  ", m["namespace"] + "." + m["key"])
print("URL: https://reewii.com/pages/" + HANDLE)
