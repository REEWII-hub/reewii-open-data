# -*- coding: utf-8 -*-
"""Quick GEO audit: JSON-LD types, page weight, citable blocks per page type."""
import re, ssl, urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

PAGES = ["/", "/collections/living-room-sofas-and-sectionals",
         "/collections/bath-and-laundry-bathroom-storage",
         "/pages/open-data", "/pages/closet-depth-sizes",
         "/pages/furniture-clearance-dimensions"]

for p in PAGES:
    url = "https://reewii.com" + p
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
        html = urllib.request.urlopen(req, timeout=40, context=ctx).read().decode("utf-8", "ignore")
    except Exception as e:
        print("%-52s ERR %s" % (p, str(e)[:60])); continue
    types = []
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        blk = m.group(1)
        types += re.findall(r'"@type"\s*:\s*"([A-Za-z]+)"', blk)
    from collections import Counter
    c = Counter(types)
    words = len(re.sub(r"<[^>]+>", " ", html).split())
    print("%-52s html=%6.1fKB words=%5d ld=%d %s"
          % (p, len(html) / 1024.0, words, len(types), dict(c)))
    for kw, label in [("last updated", "dated"), ("Updated:", "dated2"),
                      ('"dateModified"', "dateModified")]:
        if kw.lower() in html.lower():
            print("      has:", label)
