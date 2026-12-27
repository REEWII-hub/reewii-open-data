# -*- coding: utf-8 -*-
"""Diagnose landing collections with 0 H1: which template sections render a title."""
import re, sys, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def get(url):
    return OPENER.open(urllib.request.Request(url, headers=UA), timeout=45).read().decode("utf-8", "replace")


for h in sys.argv[1:]:
    html = get("https://reewii.com/collections/%s?cb=9911" % h)
    print("=== %s len=%d" % (h, len(html)))
    for pat in ["collection-title", "rw-chero", "main-collection-banner", 'section-type', "page-title"]:
        print("  %-24s %d" % (pat, html.count(pat)))
    # print the first 3 heading-ish elements with 60 chars context
    for m in re.finditer(r"<h[1-3][\s>][^>]{0,200}>", html):
        print("  HEAD:", m.group(0)[:180])
        if m.start() > 200000:
            break
