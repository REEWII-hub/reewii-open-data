# -*- coding: utf-8 -*-
"""线上核验 batch33 分片: python scripts\verify_b33_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("end-and-side-tables", "sized by the arm it serves", "num"),
 ("quilts-and-quilt-sets", "by the mattress under it", "num"),
 ("lighted-and-neon-signs-marquee", "hangs like art", "num"),
 ("christmas-candleholders", "stacked, not centered", "num"),
 ("seasonal-lighting", "hung to a line", "num"),
 ("jar-candles-soy", "how it behaves cold", "qual"),
 ("home-d-cor-wind-chimes-and-bells", "tuned, not just hung", "qual"),
 ("diffusers", "a wick problem", "qual"),
 ("artificial-plants", "read by its silhouette", "qual"),
 ("pillowcases-and-protectors", "by the pillow, not by the mattress", "qual"),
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
        print("%-42s %6dKB probe=%s note=%s" % (h[:42], len(html) // 1024, a, b))
    except Exception as ex:
        print("%-42s ERROR %s" % (h[:42], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))
