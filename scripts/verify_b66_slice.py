# -*- coding: utf-8 -*-
"""线上核验 batch 66 分片：python scripts\verify_b66_slice.py start end"""
import os, re, sys, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)

BLOCKS = [
 ("bedroom-furniture-sets-full", "furniture footprint", "num"),
 ("commercial-emergency-lighting", "Commercial emergency lighting", "num"),
 ("chairs-accent-seating", "accent chair beside a sofa", "num"),
 ("traditional-kitchen-furniture", "Traditional kitchen pieces", "qual"),
 ("mid-century-modern-kitchen-furniture", "Mid-century kitchen pieces", "qual"),
 ("doormats", "A doormat is bought", "qual"),
 ("cookware-and-small-appliances", "Cookware and small appliances", "qual"),
 ("storage-cabinets-and-lockers-garage", "Garage lockers", "qual"),
 ("photo-frames", "A photo frame is bought", "qual"),
 ("specialty-cookware", "Specialty cookware", "qual"),
]
s = int(sys.argv[1]) if len(sys.argv) > 1 else 0
e = int(sys.argv[2]) if len(sys.argv) > 2 else 5
req = urllib.request.Request
for h, probe, kind in BLOCKS[s:e]:
    try:
        html = urllib.request.urlopen(req("https://reewii.com/collections/" + h,
                                          headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read().decode("utf-8", "ignore")
    except Exception as ex:
        print("FAIL %-40s fetch %s" % (h, ex))
        continue
    ok = probe.lower() in html.lower()
    note = ("v2.4.0" in html and "10.5281/zenodo.25243603" in html) if kind == "num" else ("no dataset row" in html)
    print("%-6s %-40s %6dKB probe=%s note=%s" % ("PASS" if (ok and note) else "FAIL", h, len(html) // 1024, ok, note))
