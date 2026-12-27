# -*- coding: utf-8 -*-
"""线上核验 batch26 分片: python scripts\verify_b26_slice.py start end
数字块判据: 探针句 + v2.4.0 + concept DOI 10.5281/zenodo.25243603
定性块判据: 探针句 + "no dataset row"
"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("tap-lights", "follow counter rules", "num"),
 ("novelty-lamps-motion", "placed like a sconce", "num"),
 ("furniture-cushions", "bought to the sofa, not to the room", "num"),
 ("lighted-and-neon-signs-neon", "same rule as art", "num"),
 ("mantel-clocks", "sits on the shelf, not on the wall", "num"),
 ("christmas-tree-skirts", "measured against the stand", "qual"),
 ("fall-decor", "swaps materials rather than adding objects", "qual"),
 ("artificial-trees", "bought by the space it fills", "qual"),
 ("snow-globes", "a shelf object", "qual"),
 ("christmas-trees", "bought by trunk diameter", "qual"),
]
s = int(sys.argv[1]) if len(sys.argv) > 1 else 0
e = int(sys.argv[2]) if len(sys.argv) > 2 else len(HANDLES)
ok = 0
for h, probe, kind in HANDLES[s:e]:
    try:
        req = urllib.request.Request("https://reewii.com/collections/" + h, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=45).read().decode("utf-8", "ignore")
        a = probe in html
        if kind == "num":
            b = ("v2.4.0" in html) and (DOI in html)
        else:
            b = "no dataset row" in html
        ok += 1 if (a and b) else 0
        print("%-30s %5dKB probe=%s note=%s" % (h[:30], len(html) // 1024, a, b))
    except Exception as ex:
        print("%-30s ERROR %s" % (h[:30], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))
