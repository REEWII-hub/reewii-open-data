# -*- coding: utf-8 -*-
"""线上核验 batch43 分片: python scripts\verify_b43_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("bedding-and-textiles-bed-sheets", "sized from the mattress, never from the label", "num"),
 ("bed-sheets-2", "takes two twin XL halves", "num"),
 ("duvet-covers-and-down-comforters", "bought to the comforter inside it", "num"),
 ("alarm-clocks", "bought to the nightstand under it", "num"),
 ("string-and-led-strip-lights-christmas", "set to the cabinet it lights", "num"),
 ("security-and-flood-lights-emergency", "aimed from height", "num"),
 ("bedroom-furniture-sets", "bought to the room the bed has to fit", "num"),
 ("bath-mats-and-rugs", "goes where the floor has to stay dry", "num"),
 ("photobooth-props-photobooth", "chosen for the frame", "qual"),
 ("lamp-shades-and-sets", "chosen by the lamp it caps", "qual"),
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