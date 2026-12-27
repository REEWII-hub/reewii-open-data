# -*- coding: utf-8 -*-
"""Show context around collection-title occurrences to see the tag in use."""
import re, sys, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

h = sys.argv[1]
html = OPENER.open(urllib.request.Request("https://reewii.com/collections/%s?cb=9911" % h, headers=UA), timeout=45).read().decode("utf-8", "replace")
for m in list(re.finditer(r"collection-title", html))[:6]:
    s = max(0, m.start() - 220)
    print("---")
    print(html[s:m.start() + 120].replace("\n", " ")[:400])
print("=== heading tags sample")
for m in list(re.finditer(r"<h[1-6][\s>]", html))[:12]:
    print(html[m.start():m.start() + 140].replace("\n", " "))
