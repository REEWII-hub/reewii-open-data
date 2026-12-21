# -*- coding: utf-8 -*-
"""扫描各镜像/外站是否仍带哈佛 Dataverse DOI。"""
import os, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
URLS = [
    "https://reewii-hub.github.io/reewii-open-data/",
    "https://reewii-hub.github.io/reewii-open-data/llms.txt",
    "https://reewii-open-data-explorer.netlify.app/",
    "https://reewii-open-data-explorer.netlify.app/llms.txt",
    "https://reewii-open-data-explorer.vercel.app/",
    "https://reewii-open-data-explorer.vercel.app/llms.txt",
    "https://reewii-open-data.onrender.com/",
    "https://reewii-open-data.onrender.com/llms.txt",
    "https://reewii-open-data.pages.dev/",
    "https://reewii-open-data.pages.dev/llms.txt",
    "https://reewii-open-data.neocities.org/",
    "https://reewii-open-data.neocities.org/llms.txt",
    "https://reewii.neocities.org/",
    "https://reewii-open-data.weebly.com/open-data.html",
    "https://reewii-open-data.mystrikingly.com/",
    "https://reewii-data-reference.readthedocs.io/",
    "https://reewii.gitbook.io/reewii-docs",
    "https://huggingface.co/datasets/reewii/reewii-open-data",
    "https://huggingface.co/spaces/reewii/reewii-open-data-explorer",
    "https://www.kaggle.com/datasets/reewiishop/reewii-open-data",
    "https://dev.to/reewii",
    "https://reewiiin.substack.com/",
]
for u in URLS:
    try:
        h = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=45).read().decode("utf-8", "ignore")
    except Exception as ex:
        print("%-62s ERR %s" % (u, str(ex)[:40]))
        continue
    n = h.lower().count("10.7910")
    flag = "STALE" if n else "ok"
    print("%-62s %6dKB  10.7910=%-2d %s" % (u, len(h) // 1024, n, flag))
