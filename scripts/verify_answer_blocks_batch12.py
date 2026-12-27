# -*- coding: utf-8 -*-
"""核验 batch 12（直连抓 storefront，不走代理）。"""
import re, time, urllib.request

HANDLES = {
 "home-decor-shop": "art 30 in tall hangs with an 8 in gap",
 "home-decor": "queen headboard that tops out at 50 in",
 "kitchen-bath": "48 in double vanity in a 6 by 9 ft bath",
 "dining-kitchen": "Sixty inches from the table edge to the wall",
 "kitchen-dining": "table edge 66 in off the wall",
 "cookware": "dishwasher or oven door stands about 24 in proud",
 "bedding-and-textiles-pillows-and-cushions": "queen mattress is 60 by 80 in",
 "lighting-accessories": "Task downlights over a cabinet run",
}
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
ok = 0
for h, probe in HANDLES.items():
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://reewii.com/collections/%s" % h, headers=UA), timeout=60).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-42s FETCH FAIL %s" % (h, str(e)[:70]))
        continue
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    hit = probe.lower() in text.lower()
    note = ("v2.4.0" in text) and ("concept DOI 10.5281/zenodo.25243603" in text)
    ok += 1 if (hit and note) else 0
    print("%-42s block=%-5s note=%-5s" % (h, hit, note))
    time.sleep(0.4)
print("verified %d/%d" % (ok, len(HANDLES)))
