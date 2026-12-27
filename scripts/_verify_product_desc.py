# -*- coding: utf-8 -*-
"""校验 PDP Product schema 的 description：实体清洗 + 按句收尾（重试版）。"""
import json
import re
import time
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
      "Accept": "text/html", "Cache-Control": "no-cache"}


def fetch(u, tries=3):
    last = None
    for i in range(tries):
        try:
            return OP.open(urllib.request.Request(u, headers=UA), timeout=100).read().decode("utf-8", "ignore")
        except Exception as e:
            last = e
            time.sleep(3)
    raise last


def ld(html):
    out = []
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        try:
            out.append(json.loads(m.group(1).strip()))
        except Exception:
            pass
    return out


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


# 从 sitemap 产品分片里取两个 handle
sm = fetch("https://reewii.com/sitemap_products_1.xml?from=10631753072934&to=10708497137958")
handles = re.findall(r"<loc>https://reewii\.com/products/([^<]+)</loc>", sm)[:2]
urls = ["https://reewii.com/products/%s?v=4" % h for h in handles] + [
    "https://reewii.com/products/s-9-piece-bakeware-set-nonstick-baking-pans-set-for-oven-muffin-pan-ca-b-0h69ln4y9?v=4"]

for u in urls:
    try:
        html = fetch(u)
    except Exception as e:
        print("\n==", u[:80], "ERR", str(e)[:60])
        continue
    prod = None
    for d in ld(html):
        for n in walk(d):
            if n.get("@type") == "Product":
                prod = n
    print("\n==", u.split("/products/")[1][:60])
    if not prod:
        print("  没有 Product 节点")
        continue
    d = prod.get("description") or ""
    print("  描述长度:", len(d), "| 含实体:", bool(re.search(r"&(quot|amp|#39|nbsp|lt|gt);", d)))
    print("  结尾:", repr(d[-100:]))
    print("  offers 类型:", (prod.get("offers") or {}).get("@type"),
          "| 评分:", bool(prod.get("aggregateRating")),
          "| additionalProperty:", len(prod.get("additionalProperty") or []))
