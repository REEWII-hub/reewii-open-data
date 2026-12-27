# -*- coding: utf-8 -*-
"""核验 batch 11（直连抓 storefront，不走代理）。"""
import re, time, urllib.request

HANDLES = {
 "room-lights": "48 in apart at an 8 ft ceiling",
 "ceiling-lights": "pendant over a 36 in island countertop",
 "floor-table-lamps": "48 to 60 in above the floor",
 "outdoor-lighting": "6 to 12 in out from the door casing",
 "landscape-lighting": "0.5774 times the drop",
 "dining-table-sets": "72 by 36 in rectangular table seats six",
 "bedroom-sets": "needs 108 by 104 in",
 "kitchen-storage": "42 in aisle with one cook",
 "cabinets": "shelf run 15 in deep behind sliding doors",
 "storage-cabinets-and-lockers-cat2": "36 in opening, 24 in of hanging depth",
}
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
ok = 0
for h, probe in HANDLES.items():
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://reewii.com/collections/%s" % h, headers=UA), timeout=60).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-36s FETCH FAIL %s" % (h, str(e)[:70]))
        continue
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    hit = probe.lower() in text.lower()
    note = ("v2.4.0" in text) and ("concept DOI 10.5281/zenodo.25243603" in text)
    ok += 1 if (hit and note) else 0
    print("%-36s block=%-5s note=%-5s" % (h, hit, note))
    time.sleep(0.4)
print("verified %d/%d" % (ok, len(HANDLES)))
