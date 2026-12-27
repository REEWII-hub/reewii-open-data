# -*- coding: utf-8 -*-
"""线上核验 batch 69 分片：python scripts\verify_b69_slice.py start end"""
import os, sys, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)

BLOCKS = [
 ("display-shelving-etageres", "interior depth for a", "num"),
 ("2-seater-sofas", "A two seater is roughly", "num"),
 ("games-and-tables", "Games and tables are bought", "qual"),
 ("trash-cans", "A trash can is bought", "qual"),
 ("security-and-flood-lights-flood", "A flood light is bought", "qual"),
 ("greenhouses-and-raised-beds", "A raised bed is bought", "qual"),
 ("bows-ribbons", "Bows and ribbons are bought", "qual"),
 ("wall-and-corner-shelves", "A wall or corner shelf", "qual"),
 ("tents", "A tent is bought by the pitch", "qual"),
 ("smart-home-and-tech", "Smart home kit is bought", "qual"),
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
