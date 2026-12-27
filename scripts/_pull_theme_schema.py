# -*- coding: utf-8 -*-
"""拉取主题里与 dataset/catalog schema 有关的文件内容，存到 theme_snapshot/。"""
import io
import json
import os
import sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "theme_snapshot")
os.makedirs(OUT, exist_ok=True)

TARGETS = [
    "snippets/rw-dataset-schema.liquid",
    "snippets/rw-catalog-schema.liquid",
    "templates/page.open-data.json",
    "snippets/rw-page-faq-schema.liquid",
]

Q = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) {
    files(filenames: $names) {
      nodes {
        filename
        body { ... on OnlineStoreThemeFileBodyText { content } }
      }
    }
  }
}
"""
d = gql(Q, {"id": THEME, "names": TARGETS})
for n in d["theme"]["files"]["nodes"]:
    body = (n.get("body") or {}).get("content") or ""
    p = os.path.join(OUT, n["filename"].replace("/", "__"))
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        f.write(body)
    print("=== %s  (%d chars) -> %s" % (n["filename"], len(body), p))
    print(body)
    print()
