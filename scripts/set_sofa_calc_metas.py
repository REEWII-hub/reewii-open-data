# -*- coding: utf-8 -*-
"""Set SEO + FAQ metafields on the calculator page."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

PID = "gid://shopify/Page/174306492710"
TITLE_TAG = "Sofa Size Calculator: Max Width for Any Room | ReeWii"
DESC_TAG = ("Work out the widest sofa that fits your wall, the balanced width range for the room, "
            "recommended seat depth and whether it clears your doorway.")
FAQ = [
    {"q": "How wide a sofa fits an 8-foot wall?",
     "a": "About 60 in. Wall length in inches minus a walkway on each side: 96 − 2×18 leaves 60 in of usable run, and a 56–60 in sofa keeps the room balanced."},
    {"q": "How much space should I leave beside a sofa?",
     "a": "18 in per side is the standard editorial rule; 12 in is tight but workable in small apartments, 24 in feels generous. The calculator switches between the three."},
    {"q": "What seat depth suits a 12-foot room?",
     "a": "36–38 in. Rooms under 10 ft read best with 34–36 in, 10–12 ft with 36–38 in, deeper than 12 ft can carry 38–40 in."},
    {"q": "Will a 84-inch sofa fit through a 30-inch door?",
     "a": "Only if its depth is small. A 84×38 in frame has a 92 in diagonal against a 30×80 in opening at about 85 in, so it fails by roughly 7 in; low-back or modular pieces are the practical workaround."},
    {"q": "Does this calculator use building code requirements?",
     "a": "No. These are ReeWii editorial sizing rules built on our published open data. Accessibility clearances such as ADA have their own requirements and are documented separately."},
]

M = """
mutation($values: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $values) { metafields { namespace key type } userErrors { field message } }
}"""

vals = [
    {"ownerId": PID, "namespace": "global", "key": "title_tag", "type": "single_line_text_field", "value": TITLE_TAG},
    {"ownerId": PID, "namespace": "global", "key": "description_tag", "type": "single_line_text_field", "value": DESC_TAG},
    {"ownerId": PID, "namespace": "custom", "key": "faq_heading", "type": "single_line_text_field", "value": "Sofa sizing questions"},
    {"ownerId": PID, "namespace": "custom", "key": "faq_json", "type": "json", "value": json.dumps(FAQ, ensure_ascii=False)},
]
d = gql(M, {"values": vals})["metafieldsSet"]
print("userErrors:", d["userErrors"])
for m in d["metafields"]:
    print("  ok", m["namespace"] + "." + m["key"])
print("URL: https://reewii.com/pages/sofa-size-calculator")
