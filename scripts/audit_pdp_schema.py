# -*- coding: utf-8 -*-
"""PDP 结构化数据体检：列出全部 JSON-LD 类型与关键字段，和页面可见事实对照。

用途：找 GEO 缺口（AI 引擎读不到 FAQ / 无评分 / description 缺失等）。
"""
import json
import re
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
HANDLES = [
    "s-9-piece-bakeware-set-nonstick-baking-pans-set-for-oven-muffin-pan-ca-b-0h69ln4y9",
    "grenada-l-shape-3pcs-acacia-sectional-patio-sofa-set",
]


def ld_blocks(html):
    out = []
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        raw = m.group(1).strip()
        try:
            j = json.loads(raw)
        except Exception as e:
            out.append({"@type": "PARSE_ERROR", "err": str(e)[:60], "raw": raw[:120]})
            continue
        out.extend(j if isinstance(j, list) else [j])
    return out


for h in HANDLES:
    url = "https://reewii.com/products/%s?audit=1" % h
    html = OP.open(urllib.request.Request(url, headers=UA), timeout=90).read().decode("utf-8", "ignore")
    blocks = ld_blocks(html)
    print("\n=== %s" % h[:56])
    print("ld+json 节点:", len(blocks))
    for b in blocks:
        t = b.get("@type")
        if isinstance(t, list):
            t = "/".join(map(str, t))
        extra = ""
        if "Product" in str(t):
            offers = b.get("offers") or {}
            if isinstance(offers, list) and offers:
                offers = offers[0]
            extra = " | sku=%s brand=%s price=%s cur=%s avail=%s rating=%s reviews=%s imgs=%d desc=%d chars" % (
                b.get("sku"), (b.get("brand") or {}).get("name") if isinstance(b.get("brand"), dict) else b.get("brand"),
                offers.get("price"), offers.get("priceCurrency"), offers.get("availability"),
                (b.get("aggregateRating") or {}).get("ratingValue"),
                (b.get("aggregateRating") or {}).get("reviewCount"),
                len(b.get("image") or []) if isinstance(b.get("image"), list) else (1 if b.get("image") else 0),
                len(b.get("description") or ""))
        if "FAQPage" in str(t):
            extra = " | questions=%d" % len(b.get("mainEntity") or [])
        if "BreadcrumbList" in str(t):
            extra = " | items=%d" % len(b.get("itemListElement") or [])
        print("  -", t, extra)

    # 页面可见 FAQ 条数（折叠按钮）
    vis_faq = len(re.findall(r'aria-label="Collapse button"', html)) or len(re.findall(r"Collapse button", html))
    print("  可见 FAQ 折叠条:", vis_faq)
    # 页面可见星级与评论数
    m = re.search(r'([0-9.]+) out of 5\.0 stars', html)
    print("  可见评分:", m.group(1) if m else "-")
