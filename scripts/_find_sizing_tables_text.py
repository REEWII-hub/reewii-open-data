# -*- coding: utf-8 -*-
"""在所有 liquid/json 文件里找 'sizing tables' 这类计数文案。"""
import os
import sys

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

cand = [n for n in names if n.startswith(("sections/", "snippets/", "layout/", "templates/", "config/"))]
Q2 = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) {
    files(filenames: $names) {
      nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } }
    }
  }
}
"""
import re
found = []
for i in range(0, len(cand), 40):
    d = gql(Q2, {"id": THEME, "names": cand[i:i + 40]})
    for n in d["theme"]["files"]["nodes"]:
        c = (n.get("body") or {}).get("content") or ""
        for m in re.finditer(r".{0,80}sizing tables.{0,40}", c):
            found.append((n["filename"], m.group(0).replace("\n", " ")))
for f, s in found:
    print("%-46s %s" % (f, s))
print("\ntotal hits:", len(found))
