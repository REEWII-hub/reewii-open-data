# -*- coding: utf-8 -*-
"""线上核验 batch 71 分片：python scripts\verify_b71_slice.py start end"""
import os, sys, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)

BLOCKS = [
 ("comforter-and-bedding-sets-king", "King bedding is cut", "num"),
 ("comforter-and-bedding-sets-twin", "Twin bedding is cut", "qual"),
 ("appliance-cooktops-ovens", "A cooktop or oven", "qual"),
 ("storage-cabinets-and-lockers-locker", "A storage locker is bought", "qual"),
 ("seating-chairs", "A seating chair is bought", "qual"),
 ("minimalist-living-room-furniture", "Minimalist living room pieces", "qual"),
 ("fabric-sofas", "A fabric sofa is bought", "qual"),
 ("christmas-ornament-hooks", "Ornament hooks are bought", "qual"),
 ("bookshelves", "A bookshelf is bought by the shelf span", "qual"),
 ("bedroom-vanities-and-makeup", "A bedroom vanity is bought", "qual"),
]
s = int(sys.argv[1]) if len(sys.argv) > 1 else 0
e = int(sys.argv[2]) if len(sys.argv) > 2 else 5
for h, probe, kind in BLOCKS[s:e]:
    try:
        html = urllib.request.urlopen(urllib.request.Request(
            "https://reewii.com/collections/" + h, headers={"User-Agent": "Mozilla/5.0"}),
            timeout=120).read().decode("utf-8", "ignore")
    except Exception as ex:
        print("FAIL %-42s fetch %s" % (h, ex))
        continue
    ok = probe.lower() in html.lower()
    note = ("v2.4.0" in html and "10.5281/zenodo.25243603" in html) if kind == "num" else ("no dataset row" in html)
    print("%-6s %-42s %6dKB probe=%s note=%s" % ("PASS" if (ok and note) else "FAIL", h, len(html) // 1024, ok, note))
