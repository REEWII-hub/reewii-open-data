# -*- utf-8 -*-
"""Write the exact plan string for one handle and show what comes back."""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($q: String!) { products(first: 1, query: $q) { nodes { id handle seo { title } } } }"""
UPD = """mutation($id: ID!, $t: String!) { productUpdate(product: {id: $id, seo: {title: $t}}) {
  product { seo { title } } userErrors { field message } } }"""
plan = json.load(io.open("dist/product_seo_title_plan.json", encoding="utf-8"))
p = [x for x in plan if x["handle"].startswith(sys.argv[1])][0]
r = gql(Q, {"q": "handle:" + p["handle"]})["products"]["nodes"][0]
t = p["new"]
print("target len", len(t), repr(t))
w = gql(UPD, {"id": r["id"], "t": t})["productUpdate"]
print("returned", repr(w["product"]["seo"]["title"]), w["userErrors"])
t2 = t.replace('"', " in").replace("''", " in")
w2 = gql(UPD, {"id": r["id"], "t": t2})["productUpdate"]
print("no-quote version", repr(w2["product"]["seo"]["title"]), w2["userErrors"])
