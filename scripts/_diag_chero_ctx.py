# -*- coding: utf-8 -*-
"""Show markup context around rw-chero__title to identify the rendering section."""
import re, sys, urllib.request, time

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

for h in sys.argv[1:]:
    for attempt in range(3):
        try:
            html = OPENER.open(urllib.request.Request(
                "https://reewii.com/collections/%s?cb=9911" % h, headers=UA), timeout=45).read().decode("utf-8", "replace")
            break
        except Exception as e:
            print("retry", h, e)
            time.sleep(4)
    else:
        continue
    i = html.find("rw-chero__title")
    print("=== %s h1=%d" % (h, len(re.findall(r"<h1[\s>]", html))))
    if i < 0:
        print("   no chero")
        continue
    print(html[max(0, i - 700):i + 200].replace("\n", " ")[-900:])
