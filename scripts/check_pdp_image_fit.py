# -*- coding: utf-8 -*-
"""抽查多个商品页：确认 .pdpd-media img 已经是 contain/height auto，不再 cover 锁定 16/10。"""
import re
import urllib.request

HANDLES = [
    "s-9-piece-bakeware-set-nonstick-baking-pans-set-for-oven-muffin-pan-ca-b-0h69ln4y9",
    "mattress-sizes",  # 不是商品，用作对照（会 404/跳转，忽略）
]
# 从 sitemap 抓一批商品 handle
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}

sm = op.open(urllib.request.Request("https://reewii.com/sitemap_products_1.xml?from=1&to=999999999999",
                                    headers=UA), timeout=90).read().decode("utf-8", "ignore")
prods = re.findall(r"https://reewii\.com/products/([a-z0-9\-]+)", sm)
prods = list(dict.fromkeys(prods))
print("sitemap products:", len(prods))
sample = prods[:8] + prods[len(prods) // 2:len(prods) // 2 + 4] + prods[-4:]

ok = bad = 0
for h in sample:
    try:
        html = op.open(urllib.request.Request("https://reewii.com/products/%s?cb=%d" % (h, id(h) % 999),
                                              headers=UA), timeout=90).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-56s FETCH %s" % (h[:56], e))
        continue
    contain = ".pdpd-media img { width: 100%; height: auto; object-fit: contain" in html
    locked = re.search(r"\.pdpd-media \{[^}]*aspect-ratio:\s*16\s*/\s*10", html) is not None
    flag = "OK" if (contain and not locked) else "BAD"
    if contain and not locked:
        ok += 1
    else:
        bad += 1
    print("%-56s %s  contain=%s fixed_16_10=%s" % (h[:56], flag, contain, locked))

print("\nsample checked=%d ok=%d bad=%d" % (ok + bad, ok, bad))
