# -*- coding: utf-8 -*-
"""Sample-check collection H1 counts after banner demote fix (direct storefront, no proxy)."""
import io, random, re, sys, time, urllib.request, json

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            r = OPENER.open(req, timeout=45)
            return r.read().decode("utf-8", "replace")
        except Exception as e:
            if i == tries - 1:
                return "ERR:%s" % e
            time.sleep(2)


def stat(html):
    return (len(re.findall(r"<h1[\s>]", html)),
            len(re.findall(r"<h2[\s>]", html)),
            "rw-chero__title" in html)


handles = sys.argv[1:] or ["furniture", "sofas", "new-year-2027", "beds", "living-room",
                           "outdoor", "christmas", "decor", "kids", "chairs"]
for h in handles:
    html = get("https://reewii.com/collections/%s?cb=9911" % h)
    if html.startswith("ERR"):
        print("%-22s %s" % (h, html[:90]))
    else:
        print("%-22s h1=%d h2=%d hero=%s" % ((h,) + stat(html)))
