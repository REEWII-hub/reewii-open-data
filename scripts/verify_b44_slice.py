# -*- coding: utf-8 -*-
"""线上核验 batch44 分片: python scripts\verify_b44_slice.py start end"""
import sys, urllib.request

DOI = "10.5281/zenodo.25243603"
HANDLES = [
 ("sheets", "will not floor a dorm bed", "num"),
 ("benches-stools", "bought by the surface it serves", "num"),
 ("ottomans-and-poufs", "standing in for a coffee table", "num"),
 ("path-and-post-lights", "spaced like a hallway run", "num"),
 ("seat-cushions-and-chair-pads-chair", "bought to the seat depth under it", "num"),
 ("photobooth-props-backdrop", "hung for the camera", "qual"),
 ("gazebos-and-canopies", "bought for the wind it will meet", "qual"),
 ("bbq-grills-outdoor-cooking-supplies", "bought for the cook", "qual"),
 ("ceiling-fans", "chosen for the room volume", "qual"),
 ("sheds-and-outdoor-storage", "bought by what has to stay dry", "qual"),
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