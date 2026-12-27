# -*- utf-8 -*-
"""Retry one product's seo.description from the current plan."""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
UPD = """mutation($id: ID!, $d: String!) { productUpdate(product: {id: $id, seo: {description: $d}}) {
  product { seo { description } } userErrors { field message } } }"""
plan = json.load(io.open("dist/product_seo_desc_plan.json", encoding="utf-8"))
p = [x for x in plan if x["handle"].startswith(sys.argv[1])][0]
for i in range(3):
    try:
        w = gql(UPD, {"id": p["id"], "d": p["new"]})["productUpdate"]
        ok = (w["product"]["seo"]["description"] or "") == p["new"]
        print("attempt", i, "ok" if ok else ("userErrors %s value %r" % (w["userErrors"], w["product"]["seo"]["description"])))
        if ok:
            break
    except Exception as e:
        print("attempt", i, "EXC", str(e)[:70])
