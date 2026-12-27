# -*- utf-8 -*-
"""线上复核若干 pages 的 FAQ（可见条数 == FAQPage mainEntity 条数且顺序一致）。"""
import json, re, sys, urllib.request
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
DATA = {"winter": "data/seasonal_faq_flat.json", "spring": "data/seasonal_faq_flat.json",
        "summer": "data/seasonal_faq_flat.json", "fall": "data/seasonal_faq_flat.json"}
ok = bad = 0
for h, f in DATA.items():
    want = [x["q"] for x in json.load(open(f, encoding="utf-8"))[h]["faq"]]
    try:
        html = OP.open(urllib.request.Request("https://reewii.com/pages/%s?cb=sq1" % h, headers=UA), timeout=100).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-10s FAIL ERR %s" % (h, str(e)[:50])); bad += 1; continue
    vis = re.findall(r'class="rw-faq__q">([^<]+)<', html)
    names = []
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        if '"FAQPage"' in m.group(1):
            try:
                names = [q["name"] for q in json.loads(m.group(1).strip())["mainEntity"]]
            except Exception:
                names = []
    good = len(vis) == len(want) and names == vis
    ok += 1 if good else 0
    print("%-10s %s vis=%d schema=%d want=%d" % (h, "PASS" if good else "FAIL", len(vis), len(names), len(want)))
    if not good:
        bad += 1
print("\n%d PASS / %d FAIL" % (ok, bad))
