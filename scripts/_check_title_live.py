# -*- utf-8 -*-
"""Check live seo titles for the first N plan rows that should already be written."""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($q: String!) { products(first: 1, query: $q) { nodes { handle title seo { title } } } }"""
plan = json.load(io.open("dist/product_seo_title_plan.json", encoding="utf-8"))
n = int(sys.argv[1]) if len(sys.argv) > 1 else 6
for p in plan[:n]:
    r = gql(Q, {"q": "handle:" + p["handle"]})["products"]["nodes"][0]
    ok = "OK " if (r["seo"]["title"] or "") == p["new"] else "-- "
    print(ok, r["handle"][:42])
    print("     live:", r["seo"]["title"])
