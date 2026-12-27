# -*- coding: utf-8 -*-
"""核验 batch 8：线上集合页是否真的渲染出答案块与来源行（带 v2.4.0）。"""
import io, json, re, sys, time, urllib.request

HANDLES = {
 "furniture": "36 in clear route",
 "sofa-tables": "50 to 67 in coffee table",
 "console-and-sofa-tables": "33 to 44 in table",
 "shoe-cabinets": "60 in closet leaves a 36 in aisle",
 "bedding-and-textiles-bedding-and-blankets": "queen mattress is 60 by 80 in",
 "home-bar-furniture": "42 in bar takes a 28 to 30 in stool",
 "dining-and-kitchen": "60 by 36 in table seats six",
 "armchairs-ottomans": "pair of armchairs 62 in across",
}
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
ok = 0
for h, probe in HANDLES.items():
    url = "https://reewii.com/collections/%s" % h
    try:
        html = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-42s FETCH FAIL %s" % (h, str(e)[:80]))
        continue
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text)
    hit = probe.lower() in text.lower()
    note = ("v2.4.0" in text) and ("concept DOI 10.5281/zenodo.25243603" in text)
    ok += 1 if (hit and note) else 0
    print("%-42s block=%-5s note=%-5s bytes=%d" % (h[:42], hit, note, len(html)))
    time.sleep(0.4)
print("verified %d/%d" % (ok, len(HANDLES)))
