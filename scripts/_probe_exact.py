# -*- utf-8 -*-
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($q: String!) { products(first: 1, query: $q) { nodes { id handle seo { title } } } }"""
UPD = """mutation($id: ID!, $t: String!) { productUpdate(product: {id: $id, seo: {title: $t}}) {
  product { seo { title } } userErrors { field message } } }"""
plan = json.load(io.open("dist/product_seo_title_plan.json", encoding="utf-8"))
p = [x for x in plan if x["handle"].startswith("30-bathroom-vanity-without-top-sink")][0]
t = p["new"]
print(len(t), [hex(ord(c)) for c in t if ord(c) > 126 or c in "\"'"])
H = p["handle"]
r = gql(Q, {"q": "handle:" + H})["products"]["nodes"][0]
for i in range(2):
    w = gql(UPD, {"id": r["id"], "t": t})["productUpdate"]["product"]["seo"]["title"]
    print(i, "OK" if w == t else "NULL", repr(w))
