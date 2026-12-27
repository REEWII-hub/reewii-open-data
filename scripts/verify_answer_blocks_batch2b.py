# -*- coding: utf-8 -*-
import re, urllib.request
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
CHECKS = {
 "dining-tables": "A 60 x 36 in rectangular table seats six",
 "dining-chairs": "Pull a dining chair out with only 30 in to the wall",
 "sectionals": "A five-seat L-shaped sectional runs 120 in",
 "bed-frames": "with 2 in rails and a 3 in headboard the frame is 64 x 83 in",
 "kitchen-islands-carts": "An island plus one run needs a 42 in work aisle",
 "bar-stools": "Seat height sits 10 to 12 in below the counter",
 "tv-stands-and-media": "A 65 in screen is 56.7 in wide",
 "rugs": "An 84 in three-seat sofa takes a rug at least 100 in wide",
 "home-office-desks": "A 48 x 24 in desk is the standard home-office size",
 "apartment-sofas": "An apartment sofa is 74 in wide and 34 in deep",
}
for h, probe in CHECKS.items():
    url = "https://reewii.com/collections/%s?cb=ab2" % h
    try:
        r = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(r, timeout=90) as resp:
            st, html = resp.status, resp.read().decode("utf-8", "replace")
        txt = re.sub(r"<[^>]+>", " ", re.sub(r"<script[\s\S]*?</script>", " ", html))
        txt = re.sub(r"\s+", " ", txt)
        i = txt.find(probe[:40])
        print("%-22s %s  block=%s  note=%s" % (h, st, "YES" if i > 0 else "NO",
                                               "YES" if "concept DOI 10.5281/zenodo.25243603" in txt else "NO"))
        if i > 0:
            print("     ", txt[i:i + 190])
    except Exception as e:
        print("%-22s ERR %s" % (h, e))
