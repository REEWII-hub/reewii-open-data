# -*- coding: utf-8 -*-
"""Verify the calculator page live: H1, FAQPage JSON-LD, calculator inputs, calculations."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import firecrawl

KEY = firecrawl.load_key()
URL = "https://reewii.com/pages/sofa-size-calculator"
r, err = firecrawl.call("/v2/scrape", {"url": URL, "formats": ["html"], "onlyMainContent": False}, False, KEY)
if err:
    print("scrape FAIL", err)
    raise SystemExit(1)
d = r.get("data") or {}
html = d.get("html") or ""
print("html chars:", len(html))
print("h1 count:", len(re.findall(r"<h1[\s>]", html)))
print("title:", (d.get("metadata") or {}).get("title"))
print("has calculator inputs:", all(k in html for k in ["rwsc-wall", "rwsc-door-w", "rwsc-sofa-d"]))
print("has script: ", "rwsc-run" in html)
print("FAQPage:", html.count('"FAQPage"'), "| Question:", html.count('"Question"'))
print("WebPage:", html.count('"WebPage"'))
for m in re.finditer(r'"@type"\s*:\s*"(FAQPage|WebPage|BreadcrumbList)"', html):
    print("  schema node:", m.group(1))
