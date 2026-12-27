# -*- coding: utf-8 -*-
"""线上复核首页 FAQ：可见问答条数 + FAQPage 结构化数据 + 页面还能正常渲染。"""
import json
import re
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Accept": "text/html", "Cache-Control": "no-cache"}
html = OP.open(urllib.request.Request("https://reewii.com/?cb=faq1225", headers=UA), timeout=120).read().decode("utf-8", "ignore")
print("HTML 长度:", len(html), "| 状态正常:", "<title>" in html)

blocks = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S)
faq = [b for b in blocks if '"FAQPage"' in b]
print("JSON-LD 块数:", len(blocks), "| FAQPage 块数:", len(faq))
if faq:
    d = json.loads(faq[0])
    qs = d.get("mainEntity", [])
    print("FAQ 问题数:", len(qs))
    for q in qs:
        print("  Q:", q["name"])
        print("     A:", (q["acceptedAnswer"]["text"][:90] + "...") if len(q["acceptedAnswer"]["text"]) > 90 else q["acceptedAnswer"]["text"])

vis = re.findall(r'Common Questions About Shopping at ReeWii', html)
print("\n首页可见标题出现次数:", len(vis))
print("可见问题句是否在 HTML:", "Where does ReeWii ship from" in html, "|", "Can I check exact dimensions before I buy" in html)
