# -*- coding: utf-8 -*-
"""查 llms.txt 到底怎么来的：Admin API 里 handle=llms-txt 的页面信息 + 线上路径探测。"""
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

Q = """
{ pages(first: 5, query: "handle:llms-txt OR handle:agents.md") {
    nodes { id handle title templateSuffix updatedAt isPublished } } }
"""
print(gql(Q))

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
for u in ("https://reewii.com/pages/llms-txt", "https://reewii.com/agents.md", "https://reewii.com/llms-full.txt"):
    try:
        r = OP.open(urllib.request.Request(u, headers=UA), timeout=90)
        b = r.read().decode("utf-8", "ignore")
        print("\n%s -> %s %d chars | %s" % (u, r.status, len(b), b[:120].replace("\n", " ")))
    except Exception as e:
        print("\n%s -> ERR %s" % (u, str(e)[:80]))
