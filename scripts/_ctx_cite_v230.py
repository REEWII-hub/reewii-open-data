# -*- coding: utf-8 -*-
"""打印 cite 页里 bundle release v2.3.0 的精确片段。"""
import re
import sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa: E402

body = gql('query{ page(id:"gid://shopify/Page/173672923430"){ body } }')["page"]["body"]
for m in re.finditer(r"2\.3\.0", body):
    print("-" * 50)
    print(repr(body[max(0, m.start() - 300):m.start() + 220]))
