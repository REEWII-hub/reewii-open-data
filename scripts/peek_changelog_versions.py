# -*- coding: utf-8 -*-
import re, urllib.request
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0.0.0 Safari/537.36"
h = urllib.request.urlopen(urllib.request.Request("https://reewii.com/pages/open-data-changelog",
                                                 headers={"User-Agent": UA}), timeout=60).read().decode("utf-8", "ignore")
txt = re.sub(r"<[^>]+>", " ", h)
txt = re.sub(r"\s+", " ", txt)
for m in re.finditer(r"v[123]\.\d\.\d[^|]{0,160}", txt):
    s = m.group(0)
    if "table" in s or "row" in s:
        print("*", s[:170])
