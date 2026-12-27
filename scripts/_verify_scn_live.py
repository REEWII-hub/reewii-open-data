# -*- coding: utf-8 -*-
"""核验线上 PDP 场景卡片：是否已成链接、CTA 是否有、桌面/手机 CSS 是否生效。"""
import re
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
URLS = [
    "https://reewii.com/products/s-9-piece-bakeware-set-nonstick-baking-pans-set-for-oven-muffin-pan-ca-b-0h69ln4y9?vc=41",
    "https://reewii.com/products/grenada-l-shape-3pcs-acacia-sectional-patio-sofa-set?vc=41",
]
for u in URLS:
    h = OP.open(urllib.request.Request(u, headers=UA), timeout=90).read().decode("utf-8", "ignore")
    print("\n==", u.split("/products/")[1][:48])
    print("  card links:", re.findall(r'<a class="pdp-scn__card" href="([^"]+)"', h))
    print("  cta text  :", [x.strip()[:50] for x in re.findall(r'<p class="pdp-scn__cta">(.*?)</p>', h, re.S)][:4])
    print("  grid css  :", [" ".join(x.split()) for x in re.findall(r"\.pdp-scn__grid \{[^}]*\}", h)][:1])
    print("  snap css  :", bool(re.search(r"scroll-snap-type:\s*x mandatory", h)))
    print("  card css  :", [" ".join(x.split())[:150] for x in re.findall(r"\.pdp-scn__card \{[^}]*\}", h)][:1])
