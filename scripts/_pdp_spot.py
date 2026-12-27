# -*- utf-8 -*-
"""Spot-check the 14->30 day wording fix on a random sample of product ids."""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($id: ID!) { product(id: $id) { handle title descriptionHtml } }"""
prods = [json.loads(l) for l in open("dist/pdp_14to30_targets.jsonl", encoding="utf-8") if l.strip()]
random.seed(7)
sample = random.sample(prods, 20)
bad = 0
for p in sample:
    d = gql(Q, {"id": p["id"]})["product"]
    html = d["descriptionHtml"] or ""
    has14 = "within 14 days of delivery" in html
    has30 = "within 30 days of delivery" in html
    if has14 or not has30:
        bad += 1
    print("%-44s len %5d | 14day %s | 30day %s" % (d["handle"][:44], len(html), has14, has30))
print("bad:", bad, "/", len(sample))
