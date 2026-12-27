# -*- utf-8 -*-
"""Background schema check with long spacing (storefront 429 tolerant)."""
import json, re, sys, time, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"


def fetch(url):
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
            return op.open(req, timeout=120).read().decode("utf-8", "replace")
        except Exception as e:
            print("  retry %d %s" % (i + 1, str(e)[:40]), flush=True)
            time.sleep(60)
    return ""


for u in sys.argv[1:]:
    html = fetch(u + ("&" if "?" in u else "?") + "cb=%d" % int(time.time()))
    print("\n%s | chars %d" % (u, len(html)), flush=True)
    for t in ["CollectionPage", "BreadcrumbList", "FAQPage", "WebPage", "Organization", "ItemList"]:
        n = len(re.findall(r'"@type"\s*:\s*"%s"' % t, html))
        if n:
            print("  %-16s %d" % (t, n), flush=True)
    print("  Question        %d" % len(re.findall(r'"Question"', html)), flush=True)
    print("  h1 tags         %d" % len(re.findall(r"<h1", html)), flush=True)
    time.sleep(45)
