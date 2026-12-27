# -*- utf-8 -*-
"""按关键字列出主题文件名。"""
import sys
sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
Q = """
query($id: ID!, $after: String) {
  theme(id: $id) { files(first: 250, after: $after) {
    pageInfo { hasNextPage endCursor } nodes { filename size } } }
}
"""
files, after = [], None
while True:
    f = gql(Q, {"id": THEME, "after": after})["theme"]["files"]
    files += f["nodes"]
    if not f["pageInfo"]["hasNextPage"]:
        break
    after = f["pageInfo"]["endCursor"]

print("total:", len(files))
for kw in ("chero", "collection-hero", "collection-title", "collection-banner", "hero"):
    hits = [x["filename"] for x in files if kw in x["filename"].lower()]
    print(kw, "->", hits[:8])
