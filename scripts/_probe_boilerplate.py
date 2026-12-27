# -*- utf-8 -*-
"""确认 "Living Room Ideas / How to Furnish Your Living Room" 样板段是全站注入还是仅默认模板页。"""
import re, urllib.request
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0"}
URLS = ["/pages/lighting-placement", "/pages/apartment-furniture-clearance-chart",
        "/pages/ada-vs-design-guideline-clearance", "/pages/llms-txt", "/pages/help",
        "/pages/faq", "/pages/size-guide", "/pages/mattress-sizes", "/pages/about-us"]
for u in URLS:
    try:
        h = OP.open(urllib.request.Request("https://reewii.com" + u + "?cb=lr1", headers=UA), timeout=120).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-46s ERR %s" % (u, str(e)[:40])); continue
    n = h.count("How to Furnish Your Living Room")
    print("%-46s boilerplate=%d bytes=%d" % (u, n, len(h)))
