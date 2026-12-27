# -*- coding: utf-8 -*-
"""核验 batch 9 五个集合的线上渲染（直连，不走代理，代理出口会 429）。"""
import re, time, urllib.request

HANDLES = {
 "security-and-flood-lights-spotlight": "repeats every 36 to 48 in",
 "picture-and-display-lights": "0.5774 times the drop",
 "wall-lamps-sconces": "general wall sconce centres at 60 to 66 in",
 "dining-and-kitchen-buffets-sideboards-and-bar": "standard 60 in sideboard is 16 in deep",
 "sofas-by-material": "standard three-seat sofa is 84 in wide",
}
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
ok = 0
for h, probe in HANDLES.items():
    url = "https://reewii.com/collections/%s" % h
    try:
        html = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-46s FETCH FAIL %s" % (h[:46], str(e)[:70]))
        continue
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    hit = probe.lower() in text.lower()
    note = ("v2.4.0" in text) and ("concept DOI 10.5281/zenodo.25243603" in text)
    ok += 1 if (hit and note) else 0
    print("%-46s block=%-5s note=%-5s bytes=%d" % (h[:46], hit, note, len(html)))
    time.sleep(0.4)
print("verified %d/%d" % (ok, len(HANDLES)))
