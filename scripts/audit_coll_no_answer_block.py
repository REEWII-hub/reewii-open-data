# -*- utf-8 -*-
"""List collections with no custom.answer_block and at least 20 products."""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { handle title productsCount { count } ab: metafield(namespace: "custom", key: "answer_block") { value } } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
no = [r for r in rows if not (r.get("ab") or {}).get("value")]
print("collections", len(rows), "| without answer_block", len(no))
for r in sorted(no, key=lambda x: -x["productsCount"]["count"])[:15]:
    print("%-34s n=%-5d %s" % (r["handle"], r["productsCount"]["count"], r["title"][:40]))
