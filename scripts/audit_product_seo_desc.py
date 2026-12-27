# -*- utf-8 -*-
"""Audit product seo.description coverage: missing, too short, too long, duplicated."""
import collections, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($after: String) { products(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle title seo { title description } descriptionHtml } } }"""
CACHE = "dist/products_desc_snapshot.json"
if os.path.exists(CACHE) and "--refresh" not in sys.argv:
    rows = json.load(io.open(CACHE, encoding="utf-8"))
else:
    rows, after, has = [], None, True
    while has:
        d = gql(Q, {"after": after})["products"]
        rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
    io.open(CACHE, "w", encoding="utf-8").write(json.dumps(rows, ensure_ascii=False))
print("products", len(rows))
desc = [(r, (r.get("seo") or {}).get("description") or "") for r in rows]
miss = [r for r, d in desc if not d.strip()]
short = [(r, d) for r, d in desc if d.strip() and len(d) < 70]
longs = [(r, d) for r, d in desc if len(d) > 165]
c = collections.Counter(d.strip().lower() for r, d in desc if d.strip())
dup = sum(v for v in c.values() if v > 1)
print("missing", len(miss), "| <70 chars", len(short), "| >165 chars", len(longs), "| in dup groups", dup)
for r, d in short[:6]:
    print("  short", r["handle"][:40], "|", d)
for r, d in longs[:4]:
    print("  long ", r["handle"][:40], len(d))
print("dup samples:", [k[:60] for k, v in c.most_common(3)])
