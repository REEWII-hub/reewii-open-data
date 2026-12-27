# -*- utf-8 -*-
"""Print collections whose SEO description exceeds 160 chars, plus duplicate pairs."""
import hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor } nodes { handle title seo { description } } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
for c in rows:
    d = ((c.get("seo") or {}).get("description") or "").strip()
    if len(d) > 160:
        print("%3d %-32s %s" % (len(d), c["handle"][:32], d))
print("---- duplicate pairs")
m = {}
for c in rows:
    d = ((c.get("seo") or {}).get("description") or "").strip()
    m.setdefault(hashlib.md5(d.encode()).hexdigest(), []).append(c["handle"])
for k, v in m.items():
    if len(v) > 1:
        print(v)
