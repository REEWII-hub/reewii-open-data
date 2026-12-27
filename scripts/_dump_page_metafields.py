# -*- coding: utf-8 -*-
"""列出三个页面的 metafields（找 global.title_tag / description_tag）。"""
import sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa: E402

IDS = {
    "open-data": "gid://shopify/Page/173418971430",
    "cite": "gid://shopify/Page/173672923430",
    "changelog": "gid://shopify/Page/173673316646",
}
Q = '''query($id: ID!){ page(id:$id){ id title metafields(first:20){ edges{ node{
  namespace key type value } } } } }'''

for name, pid in IDS.items():
    d = gql(Q, {"id": pid})["page"]
    print("==", name, "|", d["title"])
    for e in d["metafields"]["edges"]:
        n = e["node"]
        print("   %s.%s (%s) = %s" % (n["namespace"], n["key"], n["type"], (n["value"] or "")[:120]))
