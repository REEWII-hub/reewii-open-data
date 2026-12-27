# -*- utf-8 -*-
import json, re, urllib.request, sys
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
h = sys.argv[1] if len(sys.argv) > 1 else "look-lr-sculpted-statement"
html = OP.open(urllib.request.Request("https://reewii.com/pages/%s?cb=dbg1" % h, headers=UA), timeout=100).read().decode("utf-8", "ignore")
vis = re.findall(r'class="rw-faq__q">([^<]+)<', html)
sch = None
for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
    if '"FAQPage"' in m.group(1):
        try:
            sch = json.loads(m.group(1).strip())
        except Exception as e:
            print("json err:", e)
names = [q["name"] for q in (sch or {}).get("mainEntity", [])]
print("VIS  ", json.dumps(vis, ensure_ascii=False))
print("NAMES", json.dumps(names, ensure_ascii=False))
data = json.load(open("data/look_tour_faq_5q.json", encoding="utf-8"))
print("WANT ", json.dumps([x["q"] for x in data[h]["faq"]], ensure_ascii=False))
