# -*- coding: utf-8 -*-
"""用 7890 代理测站外可达性。"""
import urllib.request

PROXY = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))
UA = {"User-Agent": "Mozilla/5.0 Chrome/120"}
URLS = ["https://reewii-open-data-explorer.vercel.app/?vc=diag2",
        "https://huggingface.co/datasets/ReeWii/reewii-furniture-dimensions?vc=diag2",
        "https://reewii-hub-reewii-open-data.hf.space/?vc=diag2",
        "https://reewii-open-data-demo.hf.space/?vc=diag2"]
for u in URLS:
    try:
        r = op.open(urllib.request.Request(u, headers=UA), timeout=45)
        print("%-72s %s" % (u[:66], r.getcode()))
        r.read(300)
    except Exception as e:
        print("%-72s %s" % (u[:66], str(e)[:70]))
