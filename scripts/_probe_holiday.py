# -*- coding: utf-8 -*-
import urllib.request
req = urllib.request.Request("https://reewii.com/collections/holiday", headers={"User-Agent": "Mozilla/5.0"})
html = urllib.request.urlopen(req, timeout=45).read().decode("utf-8", "ignore")
for p in ["existing palette", "room&#39;s existing palette", "Store it by room", "no dataset row"]:
    print(repr(p), p in html)
i = html.find("existing palette")
print(html[max(0, i - 120):i + 40])
