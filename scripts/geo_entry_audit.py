# -*- coding: utf-8 -*-
"""GEO 入口体检：robots.txt 里 AI 爬虫是否被挡、llms.txt 是否存在、sitemap 是否齐。"""
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}


def get(u):
    try:
        r = OP.open(urllib.request.Request(u, headers=UA), timeout=60)
        return r.status, r.read().decode("utf-8", "ignore")
    except Exception as e:
        return getattr(e, "code", "ERR"), str(e)[:80]


for u in ["https://reewii.com/robots.txt", "https://reewii.com/llms.txt", "https://reewii.com/sitemap.xml"]:
    st, body = get(u)
    print("\n=== %s -> %s (%d chars)" % (u, st, len(body) if isinstance(body, str) else 0))
    if "robots" in u or "llms" in u:
        print(body[:2200])
    else:
        print(body[:600])
