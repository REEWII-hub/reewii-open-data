# -*- coding: utf-8 -*-
import urllib.request, re
r = urllib.request.urlopen(urllib.request.Request("https://reewii.com/llms.txt?cb=ab2",
    headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}), timeout=60)
t = r.read().decode("utf-8", "replace")
print("chars", len(t))
for k in ("apartment-furniture-clearance-chart", "ada-vs-design-guideline-clearance",
          "dining-table-sizes", "bar-stool-height", "rug-sizes", "sofa-sizes", "mattress-sizes",
          "kitchen-island-aisle-width", "tv-size-viewing-distance", "desk-chair-clearance",
          "dining-chair-pullout"):
    print("%-40s %s" % (k, t.count(k)))
print("---- lines mentioning page links ----")
for line in t.splitlines():
    if "/pages/" in line:
        print(line[:160])
