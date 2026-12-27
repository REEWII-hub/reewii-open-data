# -*- coding: utf-8 -*-
"""Direct (no proxy) fetch of a storefront URL; count markers for a page-level QA pass."""
import re, sys, urllib.request

url = sys.argv[1]
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; ReeWiiQA/1.0)"})
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
html = op.open(req, timeout=90).read().decode("utf-8", "replace")
print("chars:", len(html))
checks = {
    "h1": r"<h1[\s>]",
    "input markers": r'id="rwd-l"',
    "calc root": r'id="rw-door-calc"',
    "sofa calc": r'id="rw-sofa-calc"',
    "FAQPage": r'"FAQPage"',
    "Question": r'"Question"',
    "WebPage": r'"WebPage"',
    "BreadcrumbList": r'"BreadcrumbList"',
    "Organization": r'"Organization"',
    "title tag": r"<title>([^<]+)</title>",
    "meta desc": r'name="description" content="([^"]{0,120})',
    "canonical": r'rel="canonical" href="([^"]+)"',
}
for k, pat in checks.items():
    m = re.findall(pat, html, flags=re.I)
    if k in ("title tag", "meta desc", "canonical"):
        print("  %-16s %s" % (k, (m[0][:110] if m else "MISSING")))
    else:
        print("  %-16s %d" % (k, len(m)))
