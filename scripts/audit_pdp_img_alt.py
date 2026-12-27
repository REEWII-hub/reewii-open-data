# -*- utf-8 -*-
"""Audit product image alt text coverage (and count images per product)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { products(first: 100, after: $after) { pageInfo { hasNextPage endCursor } nodes { handle title media(first: 10) { nodes { alt } } } } }"""
rows, after, has = [], None, True
while has and len(rows) < 400:
    d = gql(Q, {"after": after})["products"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

img_tot = img_alt = prod_noalt = 0
for p in rows:
    med = (p.get("media") or {}).get("nodes") or []
    bad = 0
    for m in med:
        img_tot += 1
        a = (m.get("alt") or "").strip()
        if a:
            img_alt += 1
        else:
            bad += 1
    if bad:
        prod_noalt += 1
print("products", len(rows), "images", img_tot, "with alt", img_alt, "(%.1f%%)" % (100.0 * img_alt / max(img_tot, 1)))
print("products with >=1 missing alt:", prod_noalt)
