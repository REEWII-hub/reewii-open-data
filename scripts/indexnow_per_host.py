# -*- coding: utf-8 -*-
"""按 host 逐个提交 IndexNow（key 文件必须放在各自 host 根）。"""
import json
import os
import urllib.request

P = "http://127.0.0.1:7890"
OP = urllib.request.build_opener(urllib.request.ProxyHandler({"http": P, "https": P}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = open(os.path.join(ROOT, ".indexnow_key"), encoding="utf-8").read().strip()

HOSTS = [
    ("reewii-hub.github.io", "/reewii-open-data"),
    ("reewii-open-data-explorer.netlify.app", ""),
    ("reewii-open-data-explorer.vercel.app", ""),
    ("reewii-open-data.onrender.com", ""),
    ("reewii-open-data.pages.dev", ""),
    ("reewii-open-data.neocities.org", ""),
    ("reewii-reewii-open-data-explorer.static.hf.space", ""),
]

for host, prefix in HOSTS:
    keyloc = "https://%s%s/%s.txt" % (host, prefix, KEY)
    try:
        kb = OP.open(urllib.request.Request(keyloc, headers=UA), timeout=30).read().decode().strip()
        key_ok = kb == KEY
    except Exception as e:
        print("%-46s key ERR %s" % (host, str(e)[:40]))
        continue
    base = "https://%s%s/" % (host, prefix)
    payload = {"host": host, "key": KEY, "keyLocation": keyloc,
               "urlList": [base, base + "llms.txt", base + "sitemap.xml"]}
    try:
        req = urllib.request.Request("https://api.indexnow.org/indexnow",
                                     data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json; charset=utf-8",
                                              "User-Agent": "Mozilla/5.0"})
        with OP.open(req, timeout=40) as r:
            print("%-46s key=%s submit=%s" % (host, key_ok, r.status))
    except Exception as e:
        print("%-46s key=%s submit ERR %s" % (host, key_ok, str(e)[:50]))
