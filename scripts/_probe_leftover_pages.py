# -*- utf-8 -*-
"""快速探针：5 个未加 FAQ 的页面是否真实存在、是否有长文正文；顺带看 PDP 有没有 FAQPage。"""
import json, re, urllib.request, html
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
PAGES = ["llms-txt", "open-data-changelog", "apartment-furniture-clearance-chart",
         "ada-vs-design-guideline-clearance", "lighting-placement"]
PDP = ["/products/s-9-piece-bakeware-set-nonstick-baking-pans-set-for-oven-muffin-pan-ca-b-0h69ln4y9"]

for h in PAGES:
    url = "https://reewii.com/pages/%s?cb=p1" % h
    try:
        r = OP.open(urllib.request.Request(url, headers=UA), timeout=90)
        code = r.getcode()
        raw = r.read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-36s ERR %s" % (h, str(e)[:60])); continue
    title = re.search(r"<title>(.*?)</title>", raw, re.S)
    has_faq = '"FAQPage"' in raw
    h2 = re.findall(r"<h2[^>]*>([\s\S]{0,80}?)</h2>", raw)
    h2 = [re.sub(r"<[^>]+>", "", x).strip() for x in h2]
    print("%-36s %s title=%s faq=%s h2=%d" % (h, code, (title.group(1).strip()[:40] if title else "?"), has_faq, len(h2)))
    print("      h2:", " | ".join(h2[:6]))

for p in PDP:
    try:
        raw = OP.open(urllib.request.Request("https://reewii.com" + p + "?cb=p2", headers=UA), timeout=90).read().decode("utf-8", "ignore")
    except Exception as e:
        print("PDP ERR", e); continue
    print("PDP faq=%s | ItemList=%s | Product=%s" % ('"FAQPage"' in raw, '"ItemList"' in raw, '"@type": "Product"' in raw))
