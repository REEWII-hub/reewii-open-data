# -*- coding: utf-8 -*-
"""Neocities 站点状态与可索引性检查 + IndexNow 提交（七站首页与 llms.txt）。"""
import json
import os
import re
import urllib.request

P = "http://127.0.0.1:7890"
OP = urllib.request.build_opener(urllib.request.ProxyHandler({"http": P, "https": P}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = open(os.path.join(ROOT, ".indexnow_key"), encoding="utf-8").read().strip()

# 1) Neocities 站点状态
info = None
try:
    cred = open(os.path.join(ROOT, ".neocities_cred"), encoding="utf-8").read().strip()
    user, pwd = (cred.split(":") + [""])[:2] if ":" in cred else (cred, "")
except Exception:
    user = None

u = "https://neocities.org/api/info?site=reewii-open-data"
try:
    j = json.loads(OP.open(urllib.request.Request(u, headers=UA), timeout=45).read().decode())
    info = j.get("info", {})
    print("neocities info:", {k: info.get(k) for k in
                              ("sitename", "hits", "last_updated", "domain", "tags")})
except Exception as e:
    print("neocities info ERR", str(e)[:60])

page = OP.open(urllib.request.Request("https://reewii-open-data.neocities.org/", headers=UA),
               timeout=60).read().decode("utf-8", "ignore")
robots_meta = re.findall(r'(?i)<meta[^>]+name=["\']robots["\'][^>]*>', page)
print("neocities robots meta:", robots_meta or "none (indexable)")
print("neocities canonical:", re.findall(r'(?i)<link[^>]+rel=["\']canonical["\'][^>]*>', page)[:1])

# 2) IndexNow：七站首页 + llms.txt
HOSTS = [
    ("reewii-hub.github.io", "/reewii-open-data"),
    ("reewii-open-data-explorer.netlify.app", ""),
    ("reewii-open-data-explorer.vercel.app", ""),
    ("reewii-open-data.onrender.com", ""),
    ("reewii-open-data.pages.dev", ""),
    ("reewii-open-data.neocities.org", ""),
    ("reewii-reewii-open-data-explorer.static.hf.space", ""),
]
urls = []
for host, prefix in HOSTS:
    base = "https://%s%s/" % (host, prefix)
    urls += [base, base + "llms.txt"]

payload = {"host": "reewii.com", "key": KEY, "keyLocation": "https://reewii.com/%s.txt" % KEY,
           "urlList": urls}
for endpoint in ("https://api.indexnow.org/indexnow", "https://www.bing.com/indexnow"):
    try:
        req = urllib.request.Request(endpoint, data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json; charset=utf-8",
                                              "User-Agent": "Mozilla/5.0"})
        with OP.open(req, timeout=45) as r:
            print("indexnow %-40s %s urls=%d" % (endpoint, r.status, len(urls)))
    except Exception as e:
        print("indexnow %-40s ERR %s" % (endpoint, str(e)[:60]))
