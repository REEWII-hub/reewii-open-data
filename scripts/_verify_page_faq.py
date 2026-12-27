# -*- coding: utf-8 -*-
"""复核内容页 FAQ：可见问答 + FAQPage 是否都上了，schema 与可见是否一致。"""
import json
import re
import sys
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
URLS = sys.argv[1:] or ["https://reewii.com/pages/style-japandi?cb=faq1"]


def ld_faq(html):
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        if '"FAQPage"' in m.group(1):
            try:
                return json.loads(m.group(1).strip())
            except Exception:
                return {"error": "unparsable"}
    return None


for u in URLS:
    try:
        html = OP.open(urllib.request.Request(u, headers=UA), timeout=120).read().decode("utf-8", "ignore")
    except Exception as e:
        print(u, "ERR", str(e)[:60])
        continue
    d = ld_faq(html)
    vis = re.findall(r'class="rw-faq__q">([^<]+)<', html)
    print("\n== %s" % u.replace("https://reewii.com", "")[:70])
    print("   可见问答条数:", len(vis), "| FAQPage:", "有" if d else "无",
          "| schema 问答数:", len(d.get("mainEntity", [])) if isinstance(d, dict) else "-")
    for q in vis[:8]:
        print("     -", q[:90])
    if isinstance(d, dict) and d.get("mainEntity"):
        same = [q["name"] for q in d["mainEntity"]] == vis
        print("   schema 与可见一致:", same)
