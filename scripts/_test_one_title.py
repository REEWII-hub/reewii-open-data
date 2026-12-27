# -*- utf-8 -*-
"""Write one seo title and immediately re-read it."""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
H = sys.argv[1]
plan = json.load(io.open("dist/product_seo_title_plan.json", encoding="utf-8"))
p = next(x for x in plan if x["handle"].startswith(H) or H.startswith(x["handle"][:30]))
H = p["handle"]
Q = """query($q: String!) { products(first: 1, query: $q) { nodes { id handle status seo { title } } } }"""
UPD = """mutation($id: ID!, $t: String!) { productUpdate(product: {id: $id, seo: {title: $t}}) {
  product { handle status seo { title } } userErrors { field message } } }"""
r = gql(Q, {"q": "handle:" + H})["products"]["nodes"][0]
print("before", r["status"], repr(r["seo"]["title"]))
w = gql(UPD, {"id": r["id"], "t": p["new"]})["productUpdate"]
print("write userErrors", w["userErrors"], "| returned title", repr(w["product"]["seo"]["title"]))
r2 = gql(Q, {"q": "handle:" + H})["products"]["nodes"][0]
print("after ", repr(r2["seo"]["title"]))
