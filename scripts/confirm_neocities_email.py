# -*- coding: utf-8 -*-
"""确认 Neocities 邮箱（reewii-open-data），并检查站点状态。"""
import re
import urllib.request

P = "http://127.0.0.1:7890"
OP = urllib.request.build_opener(urllib.request.ProxyHandler({"http": P, "https": P}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

url = "https://neocities.org/site/reewii-open-data/confirm_email/9f2762"
html = OP.open(urllib.request.Request(url, headers=UA), timeout=60).read().decode("utf-8", "ignore")
body = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
body = re.sub(r"<[^>]+>", " ", body)
body = re.sub(r"\s+", " ", body)
for kw in ("confirmed", "Confirm", "verified", "error", "invalid", "expired"):
    if kw.lower() in body.lower():
        i = body.lower().find(kw.lower())
        print("HIT %-10s ... %s" % (kw, body[max(0, i - 120):i + 160]))
print("---")
print(body[:400])
