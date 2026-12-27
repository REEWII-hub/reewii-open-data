# -*- coding: utf-8 -*-
import re, sys, urllib.request
HANDLES = [
 ("chandeliers", "chandelier or pendant over a dining table"),
 ("flood-security-lights", "Wall-washing a facade with floodlights"),
 ("japandi-storage-cabinets", "single rod at 24 in of hang depth"),
 ("office-storage-light", "36 in writing desk is 24 in deep"),
 ("sofa-slipcovers", "standard three-seat sofa is 84 in wide"),
 ("queen-size-bed-sets", "with 36 in accessible aisles"),
 ("modern-cabinets", "reach-in with a 30 in hinged door"),
 ("japandi-shoe-cabinet", "Bifold doors on a 72 in opening"),
]
a = int(sys.argv[1]); b = int(sys.argv[2])
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
ok = 0
for h, probe in HANDLES[a:b]:
    try:
        html = urllib.request.urlopen(urllib.request.Request("https://reewii.com/collections/%s" % h, headers=UA), timeout=25).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-32s FETCH FAIL %s" % (h, str(e)[:60])); sys.stdout.flush(); continue
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    hit = probe.lower() in text.lower()
    note = ("v2.4.0" in text) and ("concept DOI 10.5281/zenodo.25243603" in text)
    ok += 1 if (hit and note) else 0
    print("%-32s block=%-5s note=%-5s" % (h, hit, note)); sys.stdout.flush()
print("verified %d/%d" % (ok, b - a))
