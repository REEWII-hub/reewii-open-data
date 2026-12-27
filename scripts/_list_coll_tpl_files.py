# -*- coding: utf-8 -*-
"""List collection template JSON files in the theme."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
q = """query($id: ID!, $after: String) { theme(id: $id) { files(first: 250, after: $after) { nodes { filename } pageInfo { hasNextPage endCursor } } } }"""
names, after = [], None
while True:
    d = gql(q, {"id": THEME, "after": after})["theme"]["files"]
    names += [n["filename"] for n in d["nodes"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]
tj = sorted(n for n in names if n.startswith("templates/collection") and n.endswith(".json"))
print(len(tj))
for n in tj:
    print(" ", n)
