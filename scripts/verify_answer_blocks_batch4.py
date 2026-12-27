# -*- coding: utf-8 -*-
import re, urllib.request, time
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
CH = {"bedroom-storage": "A double dresser is 48 in wide and 19 in deep",
      "bath-and-laundry": "A washer and dryer side by side need a 58 in wide alcove",
      "kids-furniture": "A crib is 28 x 52 in and safe flush to the wall",
      "modern-entryway-furniture": "A three-seat sofa will not pass a 30 in door",
      "benches": "A bench on a circulation route needs 36 in of clear width"}
time.sleep(20)
for h, probe in CH.items():
    u = "https://reewii.com/collections/%s?cb=ab5" % h
    try:
        html = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read().decode("utf-8", "replace")
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
        print("%-28s 200 block=%s note=%s" % (h, "YES" if probe in txt else "NO",
                                             "YES" if "concept DOI 10.5281/zenodo.25243603" in txt else "NO"))
    except Exception as e:
        print("%-28s ERR %s" % (h, type(e).__name__))
