# -*- utf-8 -*-
"""校验 10 个头部集合页的 FAQ 是否已换成类目定制版本（首问匹配 + 5 条一致）。"""
import json, re, urllib.request

EXPECT = {
 "furniture": "What kinds of furniture does this collection cover?",
 "bedroom-furniture": "What is included in the bedroom furniture collection?",
 "lighting": "What kinds of lighting does this collection cover?",
 "shop-lighting": "What kinds of lighting does this collection cover?",
 "home-decor-shop": "What is in the decor collection?",
 "decor-1": "What is in the decor collection?",
 "home-decor": "What is in the decor collection?",
 "bedroom": "What does the bedroom collection include?",
 "shop-bedroom": "What does the bedroom collection include?",
 "dining-kitchen": "What is in the dining and kitchen collection?",
}
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 Chrome/120", "Cache-Control": "no-cache"}
ok = 0
for h, first in EXPECT.items():
    try:
        html = OP.open(urllib.request.Request("https://reewii.com/collections/%s?cb=cfaq" % h, headers=UA),
                       timeout=120).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-22s FAIL fetch %s" % (h, str(e)[:40]))
        continue
    me = []
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        try:
            o = json.loads(m.group(1).strip())
        except Exception:
            continue
        if o.get("@type") in ("FAQPage", ["FAQPage"]):
            me = o.get("mainEntity") or []
    names = [x.get("name") for x in me]
    good = len(names) == 5 and names[0] == first
    ok += good
    print("%-22s %s  n=%d first=%s" % (h, "PASS" if good else "FAIL", len(names), (names[0] or "")[:58]))
print("\n%d/%d PASS" % (ok, len(EXPECT)))
