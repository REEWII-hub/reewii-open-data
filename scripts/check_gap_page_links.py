# -*- coding: utf-8 -*-
import urllib.request, re
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
for u, probes in (("https://reewii.com/pages/open-data?cb=ab2",
                   ["apartment-furniture-clearance-chart", "ada-vs-design-guideline-clearance",
                    "dining-table-sizes", "cite-reewii-open-data"]),
                  ("https://reewii.com/collections/sectionals?cb=ab2",
                   ["apartment-furniture-clearance-chart"]),
                  ("https://reewii.com/pages/apartment-furniture-clearance-chart?cb=ab2",
                   ["ada-vs-design-guideline-clearance"]),
                  ("https://reewii.com/pages/ada-vs-design-guideline-clearance?cb=ab2",
                   ["apartment-furniture-clearance-chart"])):
    try:
        html = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read().decode("utf-8", "replace")
        print(u.split("?")[0], len(html))
        for p in probes:
            print("   %-40s %d" % (p, html.count(p)))
    except Exception as e:
        print(u, "ERR", e)
