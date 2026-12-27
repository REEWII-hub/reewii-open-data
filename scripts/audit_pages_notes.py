# -*- utf-8 -*-
"""Which data pages still lack the method/limits/citation block (rw-dp-notes)?"""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($after: String) { pages(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { handle title body } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["pages"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
print("pages", len(rows))
data = [r for r in rows if re.search(r"-sizes|-size|clearance|circulation|spacing|distance|height|width|depth|aisle|viewing", r["handle"])]
print("data-like pages", len(data), "| with notes", sum(1 for r in data if "rw-dp-notes" in (r["body"] or "")))
for r in sorted(data, key=lambda x: x["handle"]):
    flag = "OK " if "rw-dp-notes" in (r["body"] or "") else "-- "
    print(flag, r["handle"], len(r["body"] or ""))
