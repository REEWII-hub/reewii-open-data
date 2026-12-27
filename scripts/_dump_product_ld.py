# -*- coding: utf-8 -*-
"""打印 PDP 的 Product JSON-LD 原文，看 offers 到底缺什么。"""
import json
import re
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
h = "s-9-piece-bakeware-set-nonstick-baking-pans-set-for-oven-muffin-pan-ca-b-0h69ln4y9"
html = OP.open(urllib.request.Request("https://reewii.com/products/%s?audit=2" % h, headers=UA),
               timeout=90).read().decode("utf-8", "ignore")
for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.S):
    raw = m.group(1).strip()
    try:
        j = json.loads(raw)
    except Exception:
        continue
    for b in (j if isinstance(j, list) else [j]):
        if "Product" in str(b.get("@type")):
            print(json.dumps(b, ensure_ascii=False, indent=1)[:2600])
