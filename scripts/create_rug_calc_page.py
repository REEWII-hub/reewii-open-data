# -*- coding: utf-8 -*-
"""Create the Rug Size Calculator page (templateSuffix=calc3) + SEO/FAQ metafields."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

HANDLE = "rug-size-calculator"
TITLE = "Rug Size Calculator"
BODY = (
    "<p>Pick the room, enter the furniture, and this calculator returns the minimum rug rectangle, "
    "the nearest standard size that covers it, whether the rug has to be laid rotated, and how much "
    "floor is left to walk on.</p>"
    "<p>Four room types share one rule set: 8 in past each end and 18 in in front of a sofa, 24 in of "
    "chair pull-out on every side of a dining table, 18 in beside a mattress with 24 in at the foot, "
    "and a runner that leaves about 3 in of bare floor on each side of a hall. The figures come from "
    "the ReeWii rug size dataset; all numbers are inches and US rug sizing.</p>"
)
TITLE_TAG = "Rug Size Calculator: Living, Dining, Bedroom and Hallway | ReeWii"
DESC_TAG = ("Work out the rug size for your sofa, dining table, bed or hallway: minimum rectangle, "
            "nearest standard size, whether it needs rotating, and the floor you keep to walk on.")
FAQ_HEADING = "Rug sizing questions"
FAQ = [
    {"q": "What size rug for an 84-inch sofa?",
     "a": "100 × 56 in is the minimum, which is 8 in past each end and 18 in in front. That is a 6 × 9 (72 × 108 in) laid rotated, not the 8 × 10 most people buy; an 8 × 10 works but wastes more floor."},
    {"q": "How far should a rug go under a sofa?",
     "a": "The front legs should sit on the rug, which usually means the rug starts 6 to 8 in behind the front edge. A rug that only reaches the front edge makes the sofa look like it is floating."},
    {"q": "What size rug under a dining table?",
     "a": "Add 48 in to both the table length and the width — 24 in of chair pull-out on every side. A 72 × 36 in table for six needs 120 × 84 in, so a 9 × 12 is the usual answer; a 8 × 10 fails on length."},
    {"q": "What size rug for a queen bed?",
     "a": "A 60 × 80 in mattress with 18 in beside it on each side and 24 in past the foot needs 96 × 104 in. In practice that is a 9 × 12 laid with the long side under the bed, or an 8 × 10 if the rug stops at the foot of the bed."},
    {"q": "Is an 8 × 10 always the safe answer?",
     "a": "No. In a narrow living room an 8 × 10 eats the walkway; a 6 × 9 rotated leaves 2 ft on each side. The rule is furniture edge plus clearance, then the nearest standard size above that."},
    {"q": "What width runner for a hallway?",
     "a": "Hall width minus about 6 in: a 36 in hall takes a 30 in runner, a 42 in hall a 36 in or 30 in runner. Leave 3 in of bare floor on each side so the runner reads as a runner and does not slide."},
    {"q": "Do these sizes match US rug standards?",
     "a": "The standard sizes used here are the common US retail rectangles: 2 × 3, 3 × 5, 4 × 6, 5 × 8, 6 × 9, 8 × 10, 9 × 12, 10 × 14, plus 2.5 × 8 and 2.5 × 10 runners and 8 ft and 10 ft rounds. Nominal sizes vary a few inches by manufacturer."},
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
                          "templateSuffix": "calc3", "isPublished": True}})["pageCreate"]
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
