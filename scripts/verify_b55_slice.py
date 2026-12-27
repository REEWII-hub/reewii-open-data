# -*- coding: utf-8 -*-
"""线上核验 batch55 分片: python scripts\verify_b55_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("storage-beds", "A storage bed raises the mattress", "num"),
 ("christmas-village-tabletop", "bought by the shelf it takes over", "qual"),
 ("baking-mats", "bought by the tray it has to fit", "qual"),
 ("artificial-snow", "bought by the surface it covers", "qual"),
 ("string-and-led-strip-lights-solar", "bought by the hours of sun the spot gets", "qual"),
 ("specialty-clocks", "bought by where it is read from", "qual"),
 ("pillow-inserts", "bought one size up from its cover", "qual"),
 ("game-recreation", "bought by the space they are played in", "qual"),
 ("disco-ball-lamps", "bought by the room it spins in", "qual"),
 ("figurines-and-statues", "bought by the shelf it stands on", "qual"),
]
s = int(sys.argv[1]) if len(sys.argv) > 1 else 0
e = int(sys.argv[2]) if len(sys.argv) > 2 else len(HANDLES)
ok = 0
for h, probe, kind in HANDLES[s:e]:
    try:
        req = urllib.request.Request("https://reewii.com/collections/" + h, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
        a = probe in html
        b = (("v2.4.0" in html) and (DOI in html)) if kind == "num" else ("no dataset row" in html)
        ok += 1 if (a and b) else 0
        print("%-44s %6dKB probe=%s note=%s" % (h[:44], len(html) // 1024, a, b))
    except Exception as ex:
        print("%-44s ERROR %s" % (h[:44], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))