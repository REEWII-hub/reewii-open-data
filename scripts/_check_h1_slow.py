# -*- coding: utf-8 -*-
"""Slow, spaced H1 check across representative collection suffixes."""
import re, sys, time, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

for h in sys.argv[1:]:
    for attempt in range(3):
        try:
            html = OPENER.open(urllib.request.Request(
                "https://reewii.com/collections/%s?cb=9911" % h, headers=UA), timeout=45).read().decode("utf-8", "replace")
            print("%-22s h1=%d h2=%d chero=%s ch1=%s banner_h1=%s" % (
                h,
                len(re.findall(r"<h1[\s>]", html)),
                len(re.findall(r"<h2[\s>]", html)),
                "rw-chero__title" in html,
                "rw-ch1__t" in html,
                bool(re.search(r"<h1[^>]*class=\"heading-", html))))
            break
        except Exception as e:
            print("  retry %s: %s" % (h, e))
            time.sleep(6)
    time.sleep(3)
