# -*- coding: utf-8 -*-
"""线上核验 batch 70 分片：python scripts\verify_b70_slice.py start end"""
import os, sys, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)

BLOCKS = [
 ("platform-beds", "A platform bed still needs walkway", "num"),
 ("pendant-drops-and-finials", "A pendant drop or finial", "qual"),
 ("lounge-chairs", "A lounge chair is bought", "qual"),
 ("lids", "A lid is bought by the pot", "qual"),
 ("furniture-sets-wood", "A wood furniture set", "qual"),
 ("full-length-mirrors", "A full length mirror", "qual"),
 ("dolls-and-plush", "Dolls and plush are bought", "qual"),
 ("christmas-wreaths-garlands", "A wreath or garland", "qual"),
 ("steamers", "A steamer is bought", "qual"),
 ("living-roomsets", "A living room set is bought", "qual"),
]
s = int(sys.argv[1]) if len(sys.argv) > 1 else 0
e = int(sys.argv[2]) if len(sys.argv) > 2 else 5
for h, probe, kind in BLOCKS[s:e]:
    try:
        html = urllib.request.urlopen(urllib.request.Request(
            "https://reewii.com/collections/" + h, headers={"User-Agent": "Mozilla/5.0"}),
            timeout=120).read().decode("utf-8", "ignore")
    except Exception as ex:
        print("FAIL %-40s fetch %s" % (h, ex))
        continue
    ok = probe.lower() in html.lower()
    note = ("v2.4.0" in html and "10.5281/zenodo.25243603" in html) if kind == "num" else ("no dataset row" in html)
    print("%-6s %-40s %6dKB probe=%s note=%s" % ("PASS" if (ok and note) else "FAIL", h, len(html) // 1024, ok, note))
