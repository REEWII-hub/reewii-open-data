# -*- utf-8 -*-
"""Inspect seo titles of collections to restore the 28 cleared ones."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor } nodes { handle title seo { title description } } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
empty = [c["handle"] for c in rows if not ((c.get("seo") or {}).get("title") or "").strip()]
print("empty seo titles:", len(empty))
print(empty)
print("--- sample filled titles")
for c in rows[:142:7]:
    print("  %-40s | %s" % (c["handle"][:40], ((c.get("seo") or {}).get("title") or "")))
