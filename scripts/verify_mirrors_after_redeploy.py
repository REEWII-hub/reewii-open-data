# -*- coding: utf-8 -*-
"""部署后复验：镜像站与外站是否仍带哈佛 Dataverse DOI（10.7910）。"""
import os, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy", "ALL_PROXY", "all_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
TARGETS = [
    "https://reewii-open-data-explorer.netlify.app/",
    "https://reewii-open-data-explorer.netlify.app/llms.txt",
    "https://reewii-open-data.pages.dev/",
    "https://reewii-open-data.pages.dev/llms.txt",
    "https://reewii-open-data.neocities.org/",
    "https://reewii-open-data.neocities.org/llms.txt",
    "https://reewii-open-data-explorer.vercel.app/",
    "https://reewii-open-data-explorer.vercel.app/llms.txt",
    "https://reewii-reewii-open-data-explorer.static.hf.space/",
    "https://reewii-reewii-open-data-explorer.static.hf.space/llms.txt",
    "https://huggingface.co/datasets/reewii/reewii-open-data/raw/main/README.md",
]
for u in TARGETS:
    try:
        h = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read().decode("utf-8", "ignore")
    except Exception as ex:
        print("%-70s ERR %s" % (u, str(ex)[:44]))
        continue
    n = h.lower().count("10.7910")
    w = h.lower().count("withdrawn")
    print("%-70s %6dKB  doi=%-2d withdrawn=%-2d %s" % (u, len(h) // 1024, n, w, "STALE" if n and not w else "ok"))
