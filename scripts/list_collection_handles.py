# -*- coding: utf-8 -*-
import re, urllib.request

UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
h = urllib.request.urlopen(urllib.request.Request("https://reewii.com/collections", headers=UA), timeout=120).read().decode("utf-8", "replace")
hs = []
for x in re.findall(r'href="/collections/([a-z0-9\-]+)"', h):
    if x not in hs:
        hs.append(x)
print("total", len(hs))
keys = ("rug", "curtain", "desk", "kitchen", "entry", "laundry", "mirror", "bedside", "dresser",
        "sideboard", "tv", "crib", "nursery", "closet", "wardrobe", "bench", "island", "office")
print([x for x in hs if any(k in x for k in keys)])
