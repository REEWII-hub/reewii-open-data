# -*- utf-8 -*-
"""Measure answer_block duplication across collections."""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor } nodes { handle title metafield(namespace: "custom", key: "answer_block") { value } } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

sig, tot = {}, 0
for c in rows:
    v = ((c.get("metafield") or {}).get("value") or "").strip()
    if not v:
        continue
    tot += 1
    sig.setdefault(hashlib.md5(v.encode()).hexdigest()[:8], []).append((c["handle"], v[:70]))
print("collections", len(rows), "with answer_block", tot, "distinct", len(sig))
for h, items in sorted(sig.items(), key=lambda kv: -len(kv[1]))[:6]:
    print("%s x%3d  %s" % (h, len(items), items[0][1]))
