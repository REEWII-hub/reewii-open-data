# -*- coding: utf-8 -*-
"""核验 batch 10（直连抓 storefront，不走代理）。"""
import re, time, urllib.request

HANDLES = {
 "boho-nightstands": "nightstand runs 28 to 32 in high",
 "japandi-nightstands": "tops out at 20 in",
 "modern-dressers": "48 in double dresser is 19 in deep",
 "dresser": "six-drawer dresser 60 in wide",
}
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
ok = 0
for h, probe in HANDLES.items():
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://reewii.com/collections/%s" % h, headers=UA), timeout=60).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-30s FETCH FAIL %s" % (h, str(e)[:70]))
        continue
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    hit = probe.lower() in text.lower()
    note = ("v2.4.0" in text) and ("concept DOI 10.5281/zenodo.25243603" in text)
    ok += 1 if (hit and note) else 0
    print("%-30s block=%-5s note=%-5s" % (h, hit, note))
    time.sleep(0.4)
print("verified %d/%d" % (ok, len(HANDLES)))
