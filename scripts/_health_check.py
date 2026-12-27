# -*- utf-8 -*-
"""健康检查：关键 URL 状态码 + 内链块只出现一次。"""
import re, urllib.request

o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
URLS = ["https://reewii.com/", "https://reewii.com/collections/sofas?cb=13",
        "https://reewii.com/pages/sofa-sizes?cb=13", "https://reewii.com/pages/cite-reewii-open-data?cb=13",
        "https://reewii.com/pages/about-us?cb=13"]
for u in URLS:
    try:
        r = o.open(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=150)
        code, h = r.getcode(), r.read().decode("utf-8", "replace")
    except Exception as e:
        print(u, "ERR", e); continue
    n = h.count('id="rw-sizing-title"')
    err = "Liquid error" in h or "liquid error" in h.lower()
    print("%-58s %s | sizing 块 %d 次 | Liquid 错误 %s" % (u[:58], code, n, err))
