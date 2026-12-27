# -*- coding: utf-8 -*-
"""Direct storefront check of the calculator page (JSON-LD intact)."""
import re, sys, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
url = sys.argv[1] if len(sys.argv) > 1 else "https://reewii.com/pages/sofa-size-calculator?cb=8181"
html = OP.open(urllib.request.Request(url, headers=UA), timeout=45).read().decode("utf-8", "replace")
print("chars:", len(html))
print("h1:", len(re.findall(r"<h1[\s>]", html)))
for key in ["FAQPage", "Question", "WebPage", "BreadcrumbList", "Organization"]:
    print("  %-14s %d" % (key, html.count('"' + key + '"')))
print("calculator:", all(k in html for k in ["rwsc-wall", "rwsc-door-w", "rwsc-run"]))
print("faq visible:", html.count("Sofa sizing questions"))
