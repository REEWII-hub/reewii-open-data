# -*- coding: utf-8 -*-
"""cite 页再修三处：meta 行 bundle release 2.3.0 → 2.4.0；figshare 行 all 24 → 25；GitHub 行 Version 2.3.0 → 2.4.0。"""
import sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa: E402

PID = "gid://shopify/Page/173672923430"
PAIRS = [
    ("bundle release 2.3.0", "bundle release 2.4.0"),
    ("Do not cite it for all 24.", "Do not cite it for all 25."),
    ("Version 2.3.0 at <code>main</code>", "Version 2.4.0 at <code>main</code>"),
]
MUT = '''mutation u($id: ID!, $page: PageUpdateInput!) { pageUpdate(id: $id, page: $page) {
  page { handle } userErrors { field message } } }'''

body = gql('query{ page(id:"%s"){ body } }' % PID)["page"]["body"]
n0 = len(body.encode())
for old, new in PAIRS:
    c = body.count(old)
    body = body.replace(old, new)
    print("  x%d  %s" % (c, old[:60]))
r = gql(MUT, {"id": PID, "page": {"body": body}})["pageUpdate"]
print("userErrors:", r["userErrors"], "| bytes %d -> %d" % (n0, len(body.encode())))
