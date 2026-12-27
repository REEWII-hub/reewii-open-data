# -*- coding: utf-8 -*-
"""分页列出主题里所有 robots 相关文件，确认 robots.txt 是主题模板还是 Shopify 托管。"""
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
print("主题文件总数:", len(names))
print("robots 相关:", [n for n in names if "robots" in n.lower()])
print("templates 下的非 json 文件:", [n for n in names if n.startswith("templates/") and not n.endswith(".json")])
