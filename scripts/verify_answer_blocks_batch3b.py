# -*- coding: utf-8 -*-
import re, urllib.request, time
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
CH = {"bathroom-vanities": "A 48 in double vanity in a 6 x 9 ft bath",
      "wardrobes": "A 24 in deep wardrobe with sliding doors",
      "bookcases": "A standard bookcase is 10 in deep inside",
      "console-tables": "An entry console is 14 in deep and 36 in long",
      "bedroom-furniture": "A queen bed needs 132 x 116 in",
      "mirrors": "A mirror over a 60 in console hangs",
      "curtains": "A 60 in window takes a 72 in rod"}
time.sleep(20)
for h, probe in CH.items():
    u = "https://reewii.com/collections/%s?cb=ab4" % h
    try:
        html = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read().decode("utf-8", "replace")
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
        i = txt.find(probe)
        print("%-22s 200 block=%s note=%s" % (h, "YES" if i > 0 else "NO",
                                              "YES" if "concept DOI 10.5281/zenodo.25243603" in txt else "NO"))
    except Exception as e:
        print("%-22s ERR %s" % (h, type(e).__name__))
