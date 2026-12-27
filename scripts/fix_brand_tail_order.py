# -*- utf-8 -*-
"""Rewrite titles of the form "Title | REEWII - White" into "Title - White | REEWII"."""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($after: String) { products(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle seo { title } } } }"""
UPD = """mutation($id: ID!, $t: String!) { productUpdate(product: {id: $id, seo: {title: $t}}) {
  product { seo { title } } userErrors { field message } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["products"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
print("products", len(rows))
todo = []
for r in rows:
    t = ((r.get("seo") or {}).get("title") or "")
    m = re.match(r"(.*?)\s*\| REEWII - (.+)$", t)
    if m:
        tail = re.sub(r"\s*-\s*[A-Za-z]{0,2}[0-9][A-Za-z0-9]{5,}\s*$", "", m.group(2)).strip()
        head = m.group(1).strip(" ,-|")
        new = ("%s - %s | REEWII" % (head, tail)) if tail else ("%s | REEWII" % head)
        if len(new) <= 70 and new != t:
            todo.append((r["id"], r["handle"], t, new))
print("to rewrite", len(todo))
for h, t, n in [(x[1], x[2], x[3]) for x in todo[:3]]:
    print("  ", h[:30], "|", t, "->", n)
if "--apply" in sys.argv:
    from concurrent.futures import ThreadPoolExecutor

    def one(x):
        pid, h, old, new = x
        try:
            w = gql(UPD, {"id": pid, "t": new})["productUpdate"]
            if w["userErrors"] or (w["product"]["seo"]["title"] or "") != new:
                return h, "ERR %s %r" % (w["userErrors"], (w["product"]["seo"]["title"] or ""))
            return h, None
        except Exception as e:
            return h, "EXC " + str(e)[:60]
    ok = err = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        for i, (h, e) in enumerate(ex.map(one, todo), 1):
            if e:
                err += 1; print("  ", h[:40], e)
            else:
                ok += 1
            if i % 200 == 0:
                print("  ...", i, "ok", ok, "err", err)
    print("rewritten", ok, "errors", err)
