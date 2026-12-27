# -*- coding: utf-8 -*-
"""扫描线上页面是否引用哈佛 Dataverse DOI（10.7910/DVN/QESCI5）。"""
import os, re, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
URLS = ["https://reewii.com/", "https://reewii.com/pages/open-data",
        "https://reewii.com/pages/cite-reewii-open-data", "https://reewii.com/pages/open-data-changelog",
        "https://reewii.com/pages/llms-txt", "https://reewii.com/pages/buying-guide",
        "https://reewii.com/pages/size-guide", "https://reewii.com/pages/about",
        "https://reewii.com/pages/faq", "https://reewii.com/llms.txt", "https://reewii.com/agents.md",
        "https://reewii.com/pages/data-sharing-opt-out"]
NEEDLES = ["10.7910", "QESCI5", "dataverse.harvard.edu", "Dataverse"]
for u in URLS:
    try:
        h = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read().decode("utf-8", "ignore")
    except Exception as ex:
        print("%-52s ERR %s" % (u, ex))
        continue
    print("%-52s %6dKB | " % (u, len(h) // 1024) +
          " ".join("%s=%d" % (n, h.count(n)) for n in NEEDLES))
