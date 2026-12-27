# -*- coding: utf-8 -*-
"""批量复核 14 个风格页的 FAQ 上线情况。"""
import json
import re
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
STYLES = ["boho", "glam", "rustic", "modern", "japandi", "traditional", "industrial", "minimalist",
          "farmhouse", "contemporary", "scandinavian", "french-country", "shabby-chic", "mid-century-modern"]

ok = 0
for s in STYLES:
    u = "https://reewii.com/pages/style-%s?cb=q1" % s
    try:
        html = OP.open(urllib.request.Request(u, headers=UA), timeout=100).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-24s ERR %s" % (s, str(e)[:50]))
        continue
    vis = re.findall(r'class="rw-faq__q">([^<]+)<', html)
    sch = None
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        if '"FAQPage"' in m.group(1):
            try:
                sch = json.loads(m.group(1).strip())
            except Exception:
                sch = None
    n_s = len((sch or {}).get("mainEntity", []))
    names = [q["name"] for q in (sch or {}).get("mainEntity", [])]
    same = names == vis
    good = len(vis) >= 4 and n_s == len(vis) and same
    ok += 1 if good else 0
    print("%-24s 可见 %d / schema %d / 一致 %s  %s" % (s, len(vis), n_s, same, "PASS" if good else "FAIL"))
print("\n%d/%d PASS" % (ok, len(STYLES)))
