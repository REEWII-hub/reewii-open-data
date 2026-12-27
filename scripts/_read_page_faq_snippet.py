# -*- coding: utf-8 -*-
"""读 rw-page-faq-schema.liquid 与一个已带 FAQ 的 page 模板，确认 metafield 键名与结构。"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
Q = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) { files(filenames: $names) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } }
}
"""
for fn in ["snippets/rw-page-faq-schema.liquid"]:
    n = gql(Q, {"id": THEME, "names": [fn]})["theme"]["files"]["nodes"][0]
    print("===", fn)
    print((n.get("body") or {}).get("content") or "EMPTY")

M = """
{
  page(handle: "lighting-placement") {
    handle
    faq: metafield(namespace: "custom", key: "faq_json") { type value }
    ds: metafield(namespace: "custom", key: "dataset_json") { type }
  }
}
"""
d = gql(M)["page"]
print("\n=== lighting-placement metafields ===")
for k in ("faq", "ds"):
    v = d.get(k) or {}
    print("  %-4s %-12s %s" % (k, v.get("type"), (v.get("value") or "")[:300]))
