# -*- coding: utf-8 -*-
"""Count schema types + key fields on a storefront URL (direct, no proxy)."""
import re, sys, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
url = sys.argv[1]
html = op.open(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 ReeWiiQA"}), timeout=90).read().decode("utf-8", "replace")
keys = ["BlogPosting", "Article", "WebPage", "FAQPage", "BreadcrumbList", "Organization",
        "Dataset", "HowTo", "VideoObject", "datePublished", "dateModified", "author", "keywords"]
print("url:", url, "| chars", len(html))
for k in keys:
    print("  %-16s %d" % (k, len(re.findall('"%s"' % k, html))))
