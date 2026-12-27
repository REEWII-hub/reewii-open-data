# -*- utf-8 -*-
"""Audit collection SEO title/description: missing, length, duplication."""
import hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor } nodes { handle title seo { title description } } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

mt, md = {}, {}
miss_t = miss_d = long_t = long_d = 0
for c in rows:
    seo = c.get("seo") or {}
    t = (seo.get("title") or "").strip()
    dd = (seo.get("description") or "").strip()
    if not t: miss_t += 1
    if not dd: miss_d += 1
    if len(t) > 60: long_t += 1
    if len(dd) > 160: long_d += 1
    mt.setdefault(t.lower(), []).append(c["handle"])
    md.setdefault(hashlib.md5(dd.encode()).hexdigest(), []).append(c["handle"])
print("collections", len(rows))
print("missing seo title", miss_t, "| missing seo desc", miss_d)
print("title >60", long_t, "| desc >160", long_d)
print("distinct titles", len(mt), "dup groups", sum(1 for v in mt.values() if len(v) > 1 and v[0] != ""), "worst", max(len(v) for v in mt.values()))
print("distinct descs", len(md), "dup groups", sum(1 for v in md.values() if len(v) > 1 and v[0] != ""), "worst", max(len(v) for v in md.values()))
for t, hs in sorted(mt.items(), key=lambda kv: -len(kv[1]))[:5]:
    print("  %3d | %s" % (len(hs), (t or "(empty)")[:70]))
