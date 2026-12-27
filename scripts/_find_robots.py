# -*- utf-8 -*-
"""List theme files that could hold robots.txt or root-served templates."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { theme(id: "gid://shopify/OnlineStoreTheme/192958988582") { files(first: 250, after: $after) { pageInfo { hasNextPage endCursor } nodes { filename } } } }"""
after, has, names = None, True, []
while has:
    d = gql(Q, {"after": after})["theme"]["files"]
    names += [n["filename"] for n in d["nodes"]]
    has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
print(len(names))
print([n for n in names if "robots" in n or "sitemap" in n.lower() or ".xml" in n])
