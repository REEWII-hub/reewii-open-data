# -*- utf-8 -*-
import io, json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor } nodes { handle body } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["articles"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
c = collections.Counter()
for r in rows:
    b = (r["body"] or "").lower()
    c["related_reading"] += 1 if "related reading" in b else 0
    c["related_guides"] += 1 if "rw-related-guides" in b else 0
    c["sizing_refs"] += 1 if "rw-sizing-refs" in b else 0
    c["both_rr_and_sr"] += 1 if ("related reading" in b and "rw-sizing-refs" in b) else 0
print(len(rows), dict(c))
