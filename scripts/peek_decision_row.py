# -*- coding: utf-8 -*-
import urllib.request, re

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"}
req = urllib.request.Request("https://reewii.com/pages/open-data?cb=9182", headers=UA)
t = urllib.request.urlopen(req, timeout=90).read().decode("utf-8", "ignore")
i = t.find("Decision pages")
print("found at", i)
print(re.sub(r"\s+", " ", t[i - 320:i + 620]))
