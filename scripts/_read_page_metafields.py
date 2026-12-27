# -*- coding: utf-8 -*-
"""读取两个页面的 custom.* metafields（dataset_json / catalog_json / faq_json）。"""
import json
import os
import sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa

PAGES = {
    "open-data": "gid://shopify/Page/173418971430",
    "lighting-placement": "gid://shopify/Page/173705429286",
}
Q = """
query($id: ID!) {
  page(id: $id) {
    handle
    metafields(first: 30, namespace: "custom") {
      nodes { id key type value }
    }
  }
}
"""
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "theme_snapshot")
os.makedirs(OUT, exist_ok=True)

for handle, gid in PAGES.items():
    d = gql(Q, {"id": gid})
    p = d["page"]
    print("=" * 70)
    print(handle, "metafields:", len(p["metafields"]["nodes"]))
    for mf in p["metafields"]["nodes"]:
        v = mf["value"] or ""
        print("  %-16s type=%-10s len=%d" % (mf["key"], mf["type"], len(v)))
        if mf["key"] in ("dataset_json", "catalog_json", "faq_json"):
            path = os.path.join(OUT, "%s__%s.json" % (handle, mf["key"]))
            with open(path, "w", encoding="utf-8") as f:
                f.write(v)
            print("     -> saved", path)
