# -*- coding: utf-8 -*-
"""摸清 style/look/inspiration/room-tour 这批内容页的建站方式：
- Admin API 里这些页面的 handle / templateSuffix / 是否有 custom.faq_json
- 主题里有哪些 page.* 模板
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"

Q = """
{
  pages(first: 100, query: "handle:style-* OR handle:look-* OR handle:inspiration* OR handle:room-tour-*") {
    nodes {
      handle
      title
      templateSuffix
      metafield(namespace: "custom", key: "faq_json") { value }
    }
  }
}
"""
d = gql(Q)
rows = d["pages"]["nodes"]
print("页面数:", len(rows))
for r in rows:
    faq = (r.get("metafield") or {}).get("value")
    print("%-44s tpl=%-18s faq=%s" % (r["handle"], r["templateSuffix"] or "(default)", "yes" if faq else "-"))

TQ = """
query($id: ID!, $after: String) {
  theme(id: $id) { files(first: 100, after: $after) { pageInfo { hasNextPage endCursor } nodes { filename } } }
}
"""
names, after = [], None
while True:
    dd = gql(TQ, {"id": THEME, "after": after})["theme"]["files"]
    names += [n["filename"] for n in dd["nodes"]]
    if not dd["pageInfo"]["hasNextPage"]:
        break
    after = dd["pageInfo"]["endCursor"]
pt = sorted(n for n in names if n.startswith("templates/page"))
print("\npage 模板 (%d):" % len(pt))
for n in pt:
    print("  ", n)
