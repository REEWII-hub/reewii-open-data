# -*- coding: utf-8 -*-
"""打印 offers 全文 + 找出主题里生成 Product JSON-LD 的文件。"""
import json
import re
import sys
import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
h = "s-9-piece-bakeware-set-nonstick-baking-pans-set-for-oven-muffin-pan-ca-b-0h69ln4y9"
html = OP.open(urllib.request.Request("https://reewii.com/products/%s?audit=3" % h, headers=UA),
               timeout=90).read().decode("utf-8", "ignore")
for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.S):
    try:
        j = json.loads(m.group(1).strip())
    except Exception:
        continue
    for b in (j if isinstance(j, list) else [j]):
        if "Product" in str(b.get("@type")):
            print(json.dumps(b.get("offers"), ensure_ascii=False, indent=1))
            print("\n键:", sorted(b.keys()))

# 找主题里包含 "AggregateOffer" 的文件
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa
THEME = "gid://shopify/OnlineStoreTheme/192958988582"
Q1 = """
query($id: ID!, $after: String) {
  theme(id: $id) { files(first: 250, after: $after) { pageInfo { hasNextPage endCursor } nodes { filename } } }
}
"""
Q2 = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) { files(filenames: $names) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } }
}
"""
names, after = [], None
while True:
    d = gql(Q1, {"id": THEME, "after": after})["theme"]["files"]
    names += [n["filename"] for n in d["nodes"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]
cand = [n for n in names if n.startswith(("snippets/", "sections/", "layout/"))]
print("\n扫 %d 个文件找 AggregateOffer / application/ld+json" % len(cand))
for i in range(0, len(cand), 35):
    d = gql(Q2, {"id": THEME, "names": cand[i:i + 35]})["theme"]["files"]["nodes"]
    for n in d:
        c = (n.get("body") or {}).get("content") or ""
        if "AggregateOffer" in c or ("application/ld+json" in c and "Product" in c):
            print("  HIT", n["filename"], "len", len(c))
