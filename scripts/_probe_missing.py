# -*- utf-8 -*-
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($q: String!) { products(first: 1, query: $q) { nodes { id handle status seo { title } } } }"""
UPD = """mutation($id: ID!, $t: String!) { productUpdate(product: {id: $id, seo: {title: $t}}) {
  product { seo { title } } userErrors { field message } } }"""
plan = json.load(io.open("dist/product_seo_title_plan.json", encoding="utf-8"))
ms = [p for p in plan if p["kind"] == "missing"]
print("missing", len(ms))
for p in ms[:6]:
    t = p["new"]
    odd = [(c, hex(ord(c))) for c in t if ord(c) > 126 or c in "\"'"]
    r = gql(Q, {"q": "handle:" + p["handle"]})["products"]["nodes"]
    if not r:
        print("  NOT FOUND", p["handle"]); continue
    r = r[0]
    w = gql(UPD, {"id": r["id"], "t": t})["productUpdate"]["product"]["seo"]["title"]
    print("  %-40s len %d odd %s -> %s" % (p["handle"][:40], len(t), odd[:3], "OK" if w == t else "NULL"))
