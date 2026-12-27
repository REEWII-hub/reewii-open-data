# -*- utf-8 -*-
"""门禁改动后的回归抽验：内容页/政策页可见 FAQ 仍应正常渲染。"""
import re, urllib.request
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
PAGES = ["https://reewii.com/pages/style-japandi", "https://reewii.com/pages/refund-policy",
         "https://reewii.com/pages/about-us", "https://reewii.com/pages/look-lr-warm-neutral-living-room",
         "https://reewii.com/pages/winter"]
for u in PAGES:
    try:
        h = OP.open(urllib.request.Request(u + "?cb=g1", headers=UA), timeout=120).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-64s ERR %s" % (u, str(e)[:50])); continue
    vis = len(re.findall(r'class="rw-faq__q"', h))
    faq = h.count('"FAQPage"')
    print("%-64s vis=%d FAQPage=%d" % (u.split('/pages/')[1], vis, faq))
