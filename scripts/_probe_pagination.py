# -*- coding: utf-8 -*-
"""Check whether product pagination actually advances."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query($after: String) { products(first: 250, after: $after) { nodes { id } pageInfo { hasNextPage endCursor } } }
"""
cur, seen = None, set()
for i in range(6):
    d = gql(Q, {"after": cur})["products"]
    ids = [n["id"].split("/")[-1] for n in d["nodes"]]
    newt = len([x for x in ids if x not in seen])
    seen.update(ids)
    print("page", i, "first", ids[0] if ids else "-", "last", ids[-1] if ids else "-",
          "new", newt, "hasNext", d["pageInfo"]["hasNextPage"], "cursor", str(d["pageInfo"]["endCursor"])[:30])
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]
print("unique ids:", len(seen))
