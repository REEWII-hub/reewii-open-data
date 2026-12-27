# -*- coding: utf-8 -*-
import re, urllib.request, time
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
CH = {"bed-bedside-table-sets": "A nightstand lands within 2 in of the mattress top",
      "bed-frame-andbase": "A frame adds 4 in to mattress width",
      "kitchen-dining-room-tables": "Room size follows the table",
      "shop-living-room": "A three-seat sofa is 84 in wide and 38 in deep",
      "living-room": "Coffee table length runs half to two-thirds of the sofa",
      "shop-storage": "Storage works when the aisle beside it clears 36 in",
      "storage-cabinets-and-lockers": "A reach-in cabinet needs 24 in of clear interior depth",
      "shop-bedroom": "Size the bedroom around the mattress"}
time.sleep(25)
ok = 0
for h, probe in CH.items():
    u = "https://reewii.com/collections/%s?cb=b5v" % h
    try:
        html = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read().decode("utf-8", "replace")
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
        b = probe in txt
        n = "concept DOI 10.5281/zenodo.25243603" in txt
        ok += 1 if (b and n) else 0
        print("%-32s 200 block=%s note=%s" % (h, "YES" if b else "NO", "YES" if n else "NO"))
    except Exception as e:
        print("%-32s ERR %s" % (h, type(e).__name__))
print("verified %d/%d" % (ok, len(CH)))
