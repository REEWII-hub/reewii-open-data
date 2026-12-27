# -*- coding: utf-8 -*-
"""打印 open-data / cite / changelog 三页里旧口径的精确 HTML 片段。"""
import re
import sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa: E402

IDS = {
    "open-data": "gid://shopify/Page/173418971430",
    "cite": "gid://shopify/Page/173672923430",
    "changelog": "gid://shopify/Page/173673316646",
}
PATS = [r"24.table", r"24 datasets", r"24 furniture dimension", r"275 rows", r"8 releases"]

for name, pid in IDS.items():
    q = 'query{ page(id:"%s"){ title body } }' % pid
    d = gql(q)["page"]
    print("=" * 18, name)
    print("  title:", d["title"])
    body = d["body"]
    for pat in PATS:
        for m in re.finditer(pat, body, re.I):
            print("  [%s] %s" % (pat, repr(body[max(0, m.start() - 130):m.start() + 130])))
