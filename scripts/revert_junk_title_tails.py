# -*- utf-8 -*-
"""Revert dup+attr titles that got a junk tail (SKU code or a bare adjective) during the aborted apply.

Reads dist/product_seo_title_plan.json (old/new pairs), fetches a fresh snapshot, and puts back
the original title wherever the live value still equals the junk version.
"""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { products(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle seo { title } } } }"""
UPD = """mutation($id: ID!, $t: String!) { productUpdate(product: {id: $id, seo: {title: $t}}) {
  product { handle seo { title } } userErrors { field message } } }"""
ADJ = {"light", "dark", "deep", "tall", "short", "small", "medium", "large", "wide", "narrow",
       "slim", "matte", "glossy", "modern", "industrial", "vintage", "rustic", "faux", "other", "default"}


def junk_tail(new):
    if " - " not in new:
        return False
    tail = new.rsplit(" - ", 1)[1].strip()
    if re.match(r"^[A-Za-z0-9]{1,3}[0-9][A-Za-z0-9]*$", tail) and len(tail) >= 8:
        return True
    if tail.lower() in ADJ:
        return True
    return False


rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["products"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
print("fetched", len(rows))
live = {r["id"]: ((r.get("seo") or {}).get("title") or "") for r in rows}
io.open("dist/products_snapshot.json", "w", encoding="utf-8").write(json.dumps(rows, ensure_ascii=False))

plan = json.load(io.open("dist/product_seo_title_plan.json", encoding="utf-8"))
todo = [p for p in plan if p["kind"] == "dup+attr" and p["old"] and junk_tail(p["new"]) and live.get(p["id"]) == p["new"]]
print("junk tails written", len(todo))
ok = err = 0
for p in todo:
    try:
        r = gql(UPD, {"id": p["id"], "t": p["old"]})
        if r["productUpdate"]["userErrors"]:
            print("  ERR", p["handle"], r["productUpdate"]["userErrors"]); err += 1
        else:
            ok += 1
    except Exception as e:
        print("  EXC", p["handle"], str(e)[:60]); err += 1
print("reverted", ok, "errors", err)
