# -*- coding: utf-8 -*-
"""Verify all 17 collection answer blocks on the live site."""
import re, time, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
HANDLES = ("sofas", "sofas-by-size", "sectional-sofas", "beds", "storage", "dining-room", "decor",
           "tables", "chairs", "bath", "bedroom", "office", "bedside-tables", "sideboards", "kitchen",
           "bath-laundry", "baby-nursery")
ok, miss = 0, []
for hdl in HANDLES:
    u = "https://reewii.com/collections/%s?cb=%d" % (hdl, int(time.time()))
    try:
        h = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read().decode("utf-8", "replace")
    except Exception as e:
        miss.append((hdl, type(e).__name__))
        continue
    a = re.search(r'<p class="rw-aba__a">(.*?)</p>', h, re.S)
    n = re.search(r'<p class="rw-aba__n">(.*?)</p>', h, re.S)
    if a and n:
        ok += 1
        print("%-16s OK  %2d words" % (hdl, len(a.group(1).split())))
    else:
        miss.append((hdl, "no block"))
print("\n%d/%d live" % (ok, len(HANDLES)))
print("missing:", miss)
