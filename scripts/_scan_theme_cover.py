# -*- coding: utf-8 -*-
"""排查还有哪些 section 在裁图：列出主题里所有含 object-fit: cover 的 section/snippet，
并量 pdp-scenarios 用的 asset 图是不是 4:3。"""
import io
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
Q1 = """
query($id: ID!, $after: String) {
  theme(id: $id) {
    files(first: 250, after: $after) {
      pageInfo { hasNextPage endCursor }
      nodes { filename }
    }
  }
}
"""
names, after = [], None
while True:
    d = gql(Q1, {"id": THEME, "after": after})
    f = d["theme"]["files"]
    names += [n["filename"] for n in f["nodes"]]
    if not f["pageInfo"]["hasNextPage"]:
        break
    after = f["pageInfo"]["endCursor"]

cand = [n for n in names if n.startswith(("sections/", "snippets/")) and n.endswith(".liquid")]
Q2 = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) {
    files(filenames: $names) {
      nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } }
    }
  }
}
"""
print("liquid files:", len(cand))
hits = []
for i in range(0, len(cand), 40):
    batch = cand[i:i + 40]
    d = gql(Q2, {"id": THEME, "names": batch})
    for n in d["theme"]["files"]["nodes"]:
        c = (n.get("body") or {}).get("content") or ""
        if "object-fit: cover" in c or "object-fit:cover" in c:
            hits.append((n["filename"], c.count("object-fit")))

print("\n含 object-fit: cover 的文件：")
for f, n in hits:
    print("  %-48s x%d" % (f, n))
