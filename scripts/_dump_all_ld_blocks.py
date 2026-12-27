# -*- coding: utf-8 -*-
"""列出某个商品页所有 JSON-LD 块：块数、各自 @type、Product 节点数与 offers 类型。"""
import json
import re
import sys
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Accept": "text/html", "Cache-Control": "no-cache"}
u = sys.argv[1] if len(sys.argv) > 1 else "https://reewii.com/products/s-9-piece-bakeware-set-nonstick-baking-pans-set-for-oven-muffin-pan-ca-b-0h69ln4y9?dbg=1"
html = OP.open(urllib.request.Request(u, headers=UA), timeout=120).read().decode("utf-8", "ignore")

blocks = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S)
print("JSON-LD 块数:", len(blocks))


def types_of(o, depth=0):
    if isinstance(o, dict):
        t = o.get("@type")
        yield t, o
        for v in o.values():
            yield from types_of(v, depth + 1)
    elif isinstance(o, list):
        for v in o:
            yield from types_of(v, depth + 1)


for i, b in enumerate(blocks, 1):
    try:
        d = json.loads(b.strip())
    except Exception as e:
        print("块%d 解析失败: %s" % (i, str(e)[:60]))
        continue
    ts = []
    for t, node in types_of(d):
        if isinstance(t, str) and t not in ("ListItem",):
            ts.append(t)
    print("块%d: %s  len=%d" % (i, ts[:8], len(b)))
    for t, node in types_of(d):
        if t == "Product":
            off = node.get("offers") or {}
            print("    Product: name=%s | offers=%s | desc_len=%d | rating=%s | addProps=%s" % (
                (node.get("name") or "")[:40], off.get("@type") if isinstance(off, dict) else type(off).__name__,
                len(node.get("description") or ""), bool(node.get("aggregateRating")),
                len(node.get("additionalProperty") or [])))
print("\n页面可见 '&quot;' 次数:", html.count("&quot;"))
