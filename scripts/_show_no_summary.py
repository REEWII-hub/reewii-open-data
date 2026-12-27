# -*- utf-8 -*-
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor } nodes { handle summary body } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["articles"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
no = [r for r in rows if not (r.get("summary") or "").strip()]
print("missing", len(no))
for r in no[:4]:
    b = r["body"] or ""
    t = re.sub(r"<[^>]+>", " ", b)
    print("###", r["handle"], "| body", len(b), "| text", len(t))
    print("   ", t[:220].replace("\n", " "))
