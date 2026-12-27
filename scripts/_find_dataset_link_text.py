# -*- coding: utf-8 -*-
"""找 'All 7 datasets' / 'datasets, with CSV' 这类硬编码计数。"""
import os
import re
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
pat = re.compile(r".{0,70}(datasets?, with CSV|All \d+ datasets|All \d+ sizing).{0,50}")
hits = []
for i in range(0, len(cand), 40):
    d = gql(Q2, {"id": THEME, "names": cand[i:i + 40]})
    for n in d["theme"]["files"]["nodes"]:
        c = (n.get("body") or {}).get("content") or ""
        for m in pat.finditer(c):
            hits.append((n["filename"], m.group(0).replace("\n", " ")))
for f, s in hits:
    print("%-46s %s" % (f, s))
print("\ntotal:", len(hits))
