# -*- coding: utf-8 -*-
"""打印线上 Dataverse 引用上下文，判断是页面正文还是模板全局块。"""
import os, re, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
URLS = ["https://reewii.com/", "https://reewii.com/pages/open-data",
        "https://reewii.com/pages/cite-reewii-open-data",
        "https://reewii.com/pages/open-data-changelog",
        "https://reewii.com/pages/about", "https://reewii.com/llms.txt"]
for u in URLS:
    try:
        h = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read().decode("utf-8", "ignore")
    except Exception as ex:
        print("\n##### %s ERR %s" % (u, ex))
        continue
    print("\n##### %s (%d KB)" % (u, len(h) // 1024))
    for m in re.finditer(r"10\.7910", h):
        s = max(0, m.start() - 260)
        ctx = re.sub(r"\s+", " ", h[s:m.start() + 160])
        print("  ...", ctx[-400:])
