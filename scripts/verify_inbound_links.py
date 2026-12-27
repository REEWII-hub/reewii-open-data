# -*- coding: utf-8 -*-
"""核验新增入链是否上线"""
import urllib.request, random, re

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
      "Cache-Control": "no-cache"}

def get(u):
    req = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.status, r.read().decode("utf-8", "ignore")

checks = [
    ("https://reewii.com/pages/open-data", "apartment-furniture-clearance-chart", 1),
    ("https://reewii.com/pages/open-data", "ada-vs-design-guideline-clearance", 1),
    ("https://reewii.com/collections/sofas", "apartment-furniture-clearance-chart", 1),
    ("https://reewii.com/collections/beds", "apartment-furniture-clearance-chart", 1),
    ("https://reewii.com/collections/bedroom", "apartment-furniture-clearance-chart", 1),
]
for u, needle, minc in checks:
    try:
        s, t = get(u + "?cb=%d" % random.randint(1000, 9999))
        c = t.count(needle)
        print(("OK  " if c >= minc else "MISS"), u, s, "|", needle, c)
    except Exception as e:
        print("ERR", u, e)
