# -*- coding: utf-8 -*-
"""线上核验 batch24（定性块）分片: python scripts\\verify_b24_slice.py start end"""
import sys, urllib.request

HANDLES = [
 ("christmas-trees-and-toppers", "chosen together"),
 ("christmas-tree-toppers", "without a second anchor"),
 ("bath-pillow", "clears the tub edge"),
 ("bath-pillows", "Two pillow shapes"),
 ("holiday-light-storage", "a January problem"),
 ("tree-toppers-collars", "spreads the load"),
 ("stockings-and-tree-skirts", "the same purchase"),
 ("party-and-celebration-banners-and-photo-props", "do different jobs"),
 ("photobooth-props", "chosen for the camera"),
 ("christmas-stockings", "the people in the house"),
]
s = int(sys.argv[1]) if len(sys.argv) > 1 else 0
e = int(sys.argv[2]) if len(sys.argv) > 2 else len(HANDLES)
ok = 0
for h, probe in HANDLES[s:e]:
    try:
        req = urllib.request.Request("https://reewii.com/collections/" + h, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=45).read().decode("utf-8", "ignore")
        a = probe in html
        b = "no dataset row" in html
        ok += 1 if (a and b) else 0
        print("%-42s %5dKB probe=%s note=%s" % (h[:42], len(html) // 1024, a, b))
    except Exception as ex:
        print("%-42s ERROR %s" % (h[:42], ex))
    sys.stdout.flush()
print("PASS %d/%d (slice %d-%d)" % (ok, e - s, s, e))
