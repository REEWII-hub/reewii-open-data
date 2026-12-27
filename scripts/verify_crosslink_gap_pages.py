# -*- coding: utf-8 -*-
import urllib.request, time, re
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
time.sleep(45)
CH = [("https://reewii.com/pages/apartment-furniture-clearance-chart?cb=ab3", "ada-vs-design-guideline-clearance"),
      ("https://reewii.com/pages/ada-vs-design-guideline-clearance?cb=ab3", "apartment-furniture-clearance-chart"),
      ("https://reewii.com/pages/open-data?cb=ab3", "apartment-furniture-clearance-chart"),
      ("https://reewii.com/pages/open-data?cb=ab3", "ada-vs-design-guideline-clearance")]
for u, p in CH:
    for attempt in range(2):
        try:
            html = urllib.request.urlopen(urllib.request.Request(u.replace("?cb=ab3", "?cb=ab3&r=%d" % attempt),
                                                                 headers=UA), timeout=120).read().decode("utf-8", "replace")
            txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
            print("%-52s %-40s html=%d" % (u.split("?")[0][24:], p, html.count(p)))
            break
        except Exception as e:
            print("retry", type(e).__name__, e)
            time.sleep(5)
