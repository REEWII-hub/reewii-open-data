# -*- coding: utf-8 -*-
"""列出主题里与 pdp 相关的 section/snippet 文件，并逐个抓正文看谁含 .pdpd-media / .pdp-scn__media。"""
import io
import os
import sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
PULL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "theme_snapshot", "pdp")
os.makedirs(PULL, exist_ok=True)

Q = """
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
    d = gql(Q, {"id": THEME, "after": after})
    f = d["theme"]["files"]
    names += [n["filename"] for n in f["nodes"]]
    if not f["pageInfo"]["hasNextPage"]:
        break
    after = f["pageInfo"]["endCursor"]

cand = [n for n in names if n.startswith(("sections/", "snippets/")) and "pdp" in n.lower()]
print("candidates:", len(cand))
for c in cand:
    print("  ", c)

Q2 = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) {
    files(filenames: $names) {
      nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } }
    }
  }
}
"""
if cand:
    d = gql(Q2, {"id": THEME, "names": cand})
    for n in d["theme"]["files"]["nodes"]:
        c = (n.get("body") or {}).get("content") or ""
        p = os.path.join(PULL, n["filename"].replace("/", "__"))
        with io.open(p, "w", encoding="utf-8", newline="") as f:
            f.write(c)
        hits = []
        for k in (".pdpd-media", ".pdp-scn__media", "object-fit: cover"):
            if k in c:
                hits.append(k + " x%d" % c.count(k))
        print("%-52s %6d chars  %s" % (n["filename"], len(c), ", ".join(hits) or "-"))
