# -*- coding: utf-8 -*-
"""通用线上校验：README 说明 —— 传数据文件名，逐页核对可见 FAQ 条数 = FAQPage 条数、文案顺序一致。"""
import json, re, sys, urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36",
      "Cache-Control": "no-cache", "Pragma": "no-cache"}
DATA = sys.argv[1] if len(sys.argv) > 1 else "hub_faq.json"
data = json.load(open("data/" + DATA, encoding="utf-8"))
ok, bad = 0, []
for h in data:
    want = [x["q"] for x in data[h]["faq"]]
    try:
        html = OP.open(urllib.request.Request(
            "https://reewii.com/pages/%s?cb=faq1" % h, headers=UA), timeout=120).read().decode("utf-8", "ignore")
    except Exception as e:
        bad.append((h, "ERR " + str(e)[:50]))
        print("%-34s FAIL fetch" % h)
        continue
    vis = re.findall(r'class="rw-faq__q">([^<]+)<', html)
    names = []
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        if '"FAQPage"' in m.group(1):
            try:
                names = [q["name"] for q in json.loads(m.group(1).strip()).get("mainEntity", [])]
            except Exception:
                names = ["<parse error>"]
    good = len(vis) == len(want) and names == vis
    ok += good
    print("%-34s %s  vis=%d schema=%d want=%d" % (h, "PASS" if good else "FAIL", len(vis), len(names), len(want)))
    if not good:
        bad.append((h, "vis%d/schema%d/want%d" % (len(vis), len(names), len(want))))
print("\n%d/%d PASS" % (ok, len(data)))
for b in bad:
    print("  FAIL", b)
