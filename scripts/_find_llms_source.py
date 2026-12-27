# -*- coding: utf-8 -*-
"""找 llms.txt / agents.md 的产出方式：主题模板？页面？"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
Q = """
query($id: ID!, $after: String) {
  theme(id: $id) { files(first: 100, after: $after) { pageInfo { hasNextPage endCursor } nodes { filename } } }
}
"""
names, after = [], None
while True:
    d = gql(Q, {"id": THEME, "after": after})["theme"]["files"]
    names += [n["filename"] for n in d["nodes"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]
print("总文件:", len(names))
for n in names:
    if "llms" in n.lower() or "agents" in n.lower():
        print(" ", n)
