# -*- coding: utf-8 -*-
"""Poll /agents.md until the new DOI block shows (Shopify render cache TTL)."""
import re, time, urllib.request
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"
for i in range(8):
    for path in ["/agents.md", "/llms.txt"]:
        req = urllib.request.Request("https://reewii.com" + path, headers={
            "User-Agent": UA, "Cache-Control": "no-cache", "Pragma": "no-cache"})
        b = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
        print("try %d %-10s chars %d | DOI %s" % (i, path, len(b), "10.5281/zenodo.25290889" in b))
    if len(b) > 18000:
        print("updated on try", i)
        break
    time.sleep(20)
