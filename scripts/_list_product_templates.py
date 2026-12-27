# -*- coding: utf-8 -*-
"""列出主题里所有商品模板，确认 PDP 描述区/场景区只挂在一处（覆盖全站商品）。"""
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
Q2 = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) {
    files(filenames: $names) {
      nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } }
    }
  }
}
"""
names, after = [], None
while True:
    d = gql(Q1, {"id": THEME, "after": after})["theme"]["files"]
    names += [n["filename"] for n in d["nodes"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]

prodtpl = sorted(n for n in names if n.startswith("templates/product"))
print("product templates:", prodtpl)
for f in prodtpl:
    n = gql(Q2, {"id": THEME, "names": [f]})["theme"]["files"]["nodes"][0]
    c = (n.get("body") or {}).get("content") or ""
    has_desc = "pdp_description" in c or "pdp-description" in c
    has_scn = "pdp_scenarios" in c or "pdp-scenarios" in c
    print("  %-28s desc=%s scenarios=%s" % (f, has_desc, has_scn))
