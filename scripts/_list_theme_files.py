# -*- coding: utf-8 -*-
"""列出主题里含 dataset / catalog 关键字的文件。"""
import json
import sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"

Q = """
query($id: ID!, $after: String) {
  theme(id: $id) {
    files(first: 250, after: $after) {
      pageInfo { hasNextPage endCursor }
      nodes { filename size }
    }
  }
}
"""
files, after = [], None
while True:
    d = gql(Q, {"id": THEME, "after": after})
    f = d["theme"]["files"]
    files += f["nodes"]
    if not f["pageInfo"]["hasNextPage"]:
        break
    after = f["pageInfo"]["endCursor"]

print("total files:", len(files))
keys = ("dataset", "catalog", "open-data", "opendata", "schema", "ld+json", "jsonld", "seo")
hits = [x for x in files if any(k in x["filename"].lower() for k in keys)]
for h in sorted(hits, key=lambda x: -int(x["size"] or 0)):
    print("  %8s  %s" % (h["size"], h["filename"]))
