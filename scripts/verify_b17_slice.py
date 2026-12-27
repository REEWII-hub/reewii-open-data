# -*- coding: utf-8 -*-
import re, sys, urllib.request
HANDLES = [
 ("accent-chairs", "Two armchairs facing each other"),
 ("seating-fordining", "table edge 60 in off the wall"),
 ("kitchen-pantry-cabinets", "pantry run used as a passage"),
 ("wine-cabinets", "wall-length wine run at 96 in"),
 ("coat-racks", "30 in door swinging into a walk-in"),
 ("bunk-beds", "bunk guardrail has to stand 5 in"),
 ("kids-bedding", "A twin is 38 by 75 in"),
 ("boho-bookcases", "Mass-market paperbacks are 4.25 in deep"),
]
a = int(sys.argv[1]); b = int(sys.argv[2])
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
ok = 0
for h, probe in HANDLES[a:b]:
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://reewii.com/collections/%s" % h, headers=UA), timeout=25).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-30s FETCH FAIL %s" % (h, str(e)[:60])); sys.stdout.flush(); continue
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    hit = probe.lower() in text.lower()
    note = ("v2.4.0" in text) and ("concept DOI 10.5281/zenodo.25243603" in text)
    ok += 1 if (hit and note) else 0
    print("%-30s block=%-5s note=%-5s" % (h, hit, note)); sys.stdout.flush()
print("verified %d/%d" % (ok, b - a))
