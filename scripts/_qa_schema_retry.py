# -*- utf-8 -*-
"""Schema check with retry/backoff for storefront 429."""
import json, os, re, sys, time, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def fetch(url):
    for i in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36 ReeWiiQA"})
            return op.open(req, timeout=90).read().decode("utf-8", "replace")
        except Exception as e:
            print("  retry %d: %s" % (i + 1, str(e)[:50]))
            time.sleep(25)
    return ""


for url in sys.argv[1:]:
    html = fetch(url)
    print("\n%s | chars %d" % (url, len(html)))
    for t in ["BlogPosting", "Article", "WebPage", "FAQPage", "BreadcrumbList", "Organization", "CollectionPage", "ItemList", "Dataset", "Product"]:
        n = len(re.findall(r'"@type"\s*:\s*"%s"' % t, html))
        if n:
            print("  %-16s %d" % (t, n))
    print("  \"Question\"      %d" % len(re.findall(r'"Question"', html)))
    print("  h1 tags         %d" % len(re.findall(r"<h1", html)))
    time.sleep(20)
