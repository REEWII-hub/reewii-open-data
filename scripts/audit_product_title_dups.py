# -*- utf-8 -*-
"""Audit duplicate product SEO titles across the catalogue (sample 400 fetched earlier) and propose distinct rewrites."""
import json, io, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { products(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle title productType seo { title description } variants(first: 1) { nodes { price } } } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["products"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
print("products", len(rows))
g = collections.defaultdict(list)
for r in rows:
    t = ((r.get("seo") or {}).get("title") or "").strip().lower()
    if t:
        g[t].append(r)
dups = [(t, v) for t, v in g.items() if len(v) > 1]
print("dup seo-title groups", len(dups), "| products involved", sum(len(v) for _, v in dups))
for t, v in sorted(dups, key=lambda kv: -len(kv[1]))[:12]:
    print("%dx %r" % (len(v), t[:70]))
    for r in v[:4]:
        print("     ", r["handle"][:40], "|", r["title"][:60], "|", r["productType"][:20])
json.dump([{"title": t, "n": len(v), "handles": [r["handle"] for r in v]} for t, v in dups],
          io.open("dist/product_title_dups.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
