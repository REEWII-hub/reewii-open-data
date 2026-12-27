# -*- coding: utf-8 -*-
import re, sys, time, urllib.request
HANDLES = [
 ("shoe-racks-and-cabinets", "reach-in closet 72 in wide"),
 ("modern-shoe-cabinets", "freestanding armoire takes the same 24 in"),
 ("storage-benches", "bench at the foot of the bed needs 18 in"),
 ("all-mirrors", "75 to 80 in above the floor"),
 ("vanity-lights", "Sconces either side of a vanity mirror"),
 ("blankets-throws", "60 in wide throw matches a queen"),
 ("basic-bedding", "full mattress is 54 by 75 in"),
 ("comforters", "California king is 72 by 84 in"),
 ("bar-cabinets", "bar cabinet runs deeper than a dining sideboard"),
 ("japandi-entryway-furniture", "36 in clear route past the console"),
]
a = int(sys.argv[1]); b = int(sys.argv[2])
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
ok = 0
for h, probe in HANDLES[a:b]:
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://reewii.com/collections/%s" % h, headers=UA), timeout=25).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-38s FETCH FAIL %s" % (h, str(e)[:60])); sys.stdout.flush(); continue
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    hit = probe.lower() in text.lower()
    note = ("v2.4.0" in text) and ("concept DOI 10.5281/zenodo.25243603" in text)
    ok += 1 if (hit and note) else 0
    print("%-38s block=%-5s note=%-5s" % (h, hit, note)); sys.stdout.flush()
print("verified %d/%d" % (ok, b - a))
