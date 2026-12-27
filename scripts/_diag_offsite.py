# -*- coding: utf-8 -*-
"""诊断：站外 3 个失败点在不同代理设置下的可达性。"""
import urllib.request

URLS = ["https://reewii-open-data-explorer.vercel.app/?vc=diag",
        "https://huggingface.co/datasets/ReeWii/reewii-furniture-dimensions?vc=diag",
        "https://reewii-open-data-demo.hf.space/?vc=diag",
        "https://reewii.com/llms.txt?vc=diag"]
UA = {"User-Agent": "Mozilla/5.0 Chrome/120"}

for name, handler in (("no-proxy", urllib.request.ProxyHandler({})),
                      ("system-proxy", urllib.request.ProxyHandler())):
    op = urllib.request.build_opener(handler)
    for u in URLS:
        try:
            r = op.open(urllib.request.Request(u, headers=UA), timeout=45)
            print("%-14s %-70s %s" % (name, u[:60], r.getcode()))
            r.read(500)
        except Exception as e:
            print("%-14s %-70s %s" % (name, u[:60], str(e)[:70]))
