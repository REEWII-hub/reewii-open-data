# -*- utf-8 -*-
"""Retry only the products whose seo.description write failed in the last run."""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
UPD = """mutation($id: ID!, $d: String!) { productUpdate(product: {id: $id, seo: {description: $d}}) {
  product { seo { description } } userErrors { field message } } }"""
plan = json.load(io.open("dist/product_seo_desc_plan.json", encoding="utf-8"))
fails = []
for line in io.open("dist/desc_apply.log", encoding="utf-8", errors="ignore"):
    if " EXC " in line or " NULLED " in line or " ERR " in line:
        tok = line.strip().split()[0]
        fails.append(tok)
print("failed handles in log", len(fails))
todo = [p for p in plan if p["handle"].startswith(tuple(fails))] if fails else []
print("matched plan rows", len(todo))
ok = 0
for p in todo:
    for attempt in range(2):
        try:
            w = gql(UPD, {"id": p["id"], "d": p["new"]})["productUpdate"]
            if not w["userErrors"] and (w["product"]["seo"]["description"] or "") == p["new"]:
                ok += 1
                break
        except Exception as e:
            print("  retry", p["handle"][:30], str(e)[:50])
print("retried ok", ok)
