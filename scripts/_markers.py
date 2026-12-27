# -*- coding: utf-8 -*-
"""Check that specific marker strings appear on a storefront page (direct fetch)."""
import sys, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
url = sys.argv[1]
needles = sys.argv[2:]
html = op.open(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 ReeWiiQA"}), timeout=90).read().decode("utf-8", "replace")
print("chars", len(html))
for n in needles:
    print("  %-28s %d" % (n, html.count(n)))
