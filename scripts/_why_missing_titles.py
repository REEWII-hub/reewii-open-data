# -*- utf-8 -*-
"""Show why 194 products still read as missing: compare plan new vs live seo title."""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($q: String!) { products(first: 1, query: $q) { nodes { handle title seo { title description } } } }"""
plan = json.load(io.open("dist/product_seo_title_plan.json", encoding="utf-8"))
ms = [p for p in plan if p["kind"] == "missing"]
print("missing rows", len(ms))
for p in ms[:8]:
    r = gql(Q, {"q": "handle:" + p["handle"]})["products"]["nodes"][0]
    print(" ", r["handle"][:44])
    print("    live:", repr(r["seo"]["title"]))
    print("    want:", repr(p["new"]))
