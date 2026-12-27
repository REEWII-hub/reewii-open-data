# -*- utf-8 -*-
"""Audit product SEO titles/descriptions: duplicates, length, missing."""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { products(first: 100, after: $after) { pageInfo { hasNextPage endCursor } nodes { handle title seo { title description } } } }"""
rows, after, has = [], None, True
while has and len(rows) < 400:
    d = gql(Q, {"after": after})["products"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

tdup, ddup, missing_t, missing_d = {}, {}, 0, 0
long_t = long_d = 0
for p in rows:
    seo = p.get("seo") or {}
    t = (seo.get("title") or "").strip()
    ds = (seo.get("description") or "").strip()
    if not t:
        missing_t += 1; t = p["title"]
    if not ds:
        missing_d += 1
    if len(t) > 60: long_t += 1
    if len(ds) > 160: long_d += 1
    tdup.setdefault(t.lower(), 0); tdup[t.lower()] += 1
    ddup.setdefault(hashlib.md5(ds.encode()).hexdigest(), 0); ddup[hashlib.md5(ds.encode()).hexdigest()] += 1

print("products", len(rows))
print("missing seo title", missing_t, "| missing seo desc", missing_d)
print("title >60 chars", long_t, "| desc >160 chars", long_d)
print("distinct titles", len(tdup), "| dup-title groups", sum(1 for v in tdup.values() if v > 1), "| worst", max(tdup.values()))
print("distinct descs", len(ddup), "| dup-desc groups", sum(1 for v in ddup.values() if v > 1), "| worst", max(ddup.values()))
worst = sorted(tdup.items(), key=lambda kv: -kv[1])[:5]
for w in worst:
    print("  %3d x %s" % (w[1], w[0][:70]))
