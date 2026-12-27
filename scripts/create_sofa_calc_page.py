# -*- coding: utf-8 -*-
"""Create the Sofa Size Calculator page (templateSuffix=calc) with SEO + FAQ metafields."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

HANDLE = "sofa-size-calculator"
TITLE = "Sofa Size Calculator"
BODY = (
    "<p>Pick the wall, the room depth and the door opening, and this calculator returns the widest sofa "
    "that still leaves a usable walkway, the width range that looks balanced in the room, the seat depth "
    "that suits your depth, and whether the frame clears your entry. Figures follow the ReeWii Open Data "
    "sofa sizing and doorway tables; every output states its walkway assumption.</p>"
    "<p>All numbers are inches and feet, US retail sizing. For the underlying rows see "
    "<a href=\"/pages/sofa-sizes\">the sofa size dataset</a>.</p>"
)
TITLE_TAG = "Sofa Size Calculator: Max Width for Any Room | ReeWii"
DESC_TAG = ("Work out the widest sofa that fits your wall, the balanced width range for the room, "
            "recommended seat depth and whether it clears your doorway.")
FAQ = [
    {"q": "How wide a sofa fits an 8-foot wall?",
     "a": "About 60 in. The rule is wall length in inches minus a walkway on each side, so 96 in − 2×18 in leaves 60 in of usable run, and a 56–60 in sofa keeps the room balanced."},
    {"q": "How much space should I leave beside a sofa?",
     "a": "18 in per side is the standard editorial rule; 12 in is tight but workable in small apartments, 24 in feels generous. The calculator lets you switch between the three."},
    {"q": "What seat depth suits a 12-foot room?",
     "a": "36–38 in. Rooms under 10 ft read best with 34–36 in, 10–12 ft with 36–38 in, and rooms deeper than 12 ft can carry 38–40 in."},
    {"q": "Will a 84-inch sofa fit through a 30-inch door?",
     "a": "Only if its depth is small. A 84×38 in frame has a 92 in diagonal against a 30×80 in opening at roughly 85 in, so it fails by about 7 in; low-back or modular pieces are the practical workaround."},
    {"q": "Does this calculator use building code requirements?",
     "a": "No. These are ReeWii editorial sizing rules built on our published open data. Accessibility clearances such as ADA have their own requirements and are documented separately."},
]
FAQ_HEADING = "Sofa sizing questions"

Q1 = """
mutation($page: PageCreateInput!) {
  pageCreate(page: $page) {
    page { id handle title templateSuffix }
    userErrors { field message }
  }
}"""

Q2 = """
mutation($metafields: [MetafieldIdentifierInput!]!, $values: [MetafieldInput!]!) {
  metafieldsSet(metafields: $values) { metafields { id namespace key } userErrors { field message } }
}"""

pages = gql("query { pages(first: 250) { nodes { handle id } } }")["pages"]["nodes"]
existing = [p for p in pages if p["handle"] == HANDLE]
if existing:
    print("page already exists:", existing[0]["id"])
    pid = existing[0]["id"]
else:
    d = gql(Q1, {"page": {
        "title": TITLE, "handle": HANDLE, "body": BODY,
        "templateSuffix": "calc", "isPublished": True,
    }})["pageCreate"]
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
d = gql(Q2, {"metafields": [], "values": vals})["metafieldsSet"]
print("metafields userErrors:", d["userErrors"])
for m in d["metafields"]:
    print("  ", m["namespace"] + "." + m["key"])
print("URL: https://reewii.com/pages/" + HANDLE)
