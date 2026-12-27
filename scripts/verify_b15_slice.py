# -*- coding: utf-8 -*-
import re, sys, urllib.request
HANDLES = [
 ("decor-1", "grid of six 12 in pieces"),
 ("table-lamps", "Two numbers govern a table lamp"),
 ("lighted-neon-signs", "sign over a mantel 48 in high"),
 ("clocks", "wall clock in a hallway with no furniture"),
 ("under-cabinet-lights", "Task light over a counter sits 12 to 18 in"),
 ("wall-lights-and-sconces-sconce", "wall sconce is centred 60 to 66 in"),
 ("night-lights", "Path lighting down a hallway repeats"),
 ("bath-accessories-cat2", "36 in vanity in a 4 by 6 ft powder room"),
 ("slipcovers-sofa", "A loveseat is 58 in wide"),
 ("home-office", "48 in home desk with two monitors"),
]
a = int(sys.argv[1]); b = int(sys.argv[2])
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
ok = 0
for h, probe in HANDLES[a:b]:
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://reewii.com/collections/%s" % h, headers=UA), timeout=25).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-34s FETCH FAIL %s" % (h, str(e)[:60])); sys.stdout.flush(); continue
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    hit = probe.lower() in text.lower()
    note = ("v2.4.0" in text) and ("concept DOI 10.5281/zenodo.25243603" in text)
    ok += 1 if (hit and note) else 0
    print("%-34s block=%-5s note=%-5s" % (h, hit, note)); sys.stdout.flush()
print("verified %d/%d" % (ok, b - a))
