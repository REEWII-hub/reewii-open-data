# -*- coding: utf-8 -*-
"""Spot-check: answer blocks on collections + ItemList + DOI, one pass."""
import re, time, urllib.request
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"


def get(u):
    req = urllib.request.Request(u + ("&" if "?" in u else "?") + "t=%d" % time.time(),
                                 headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=90).read().decode("utf-8", "ignore")


cols = ["dressers", "bedroom-furniture", "sofas", "dining-tables", "mattresses-collection"]
cols = ["dressers", "japandi-living-room", "fall-decor", "shop-by-style", "christmas-wreaths"]
for c in cols:
    h = get("https://reewii.com/collections/" + c)
    m = re.search(r'<p class="rw-aba__a">(.*?)</p>', h, re.S)
    print("%-22s chars %8d | aba %-5s | %s" % (
        c, len(h), m is not None, (re.sub(r"\s+", " ", m.group(1))[:90] if m else "")))
