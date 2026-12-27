# -*- utf-8 -*-
"""Fetch a storefront URL through the US proxy and count schema markers."""
import re, sys, time, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0 Safari/537.36"
url = sys.argv[1]
r = op.open(urllib.request.Request("%s?cb=%d" % (url, int(time.time())),
                                   headers={"User-Agent": UA, "Accept": "text/html"}), timeout=60)
x = r.read().decode("utf-8", "replace")
print("status", r.status, "len", len(x))
for k in ["FAQPage", '"Question"', "acceptedAnswer", "CollectionPage", "BreadcrumbList", "<h1", "rw-collection-faq"]:
    print("  %-16s %d" % (k, x.count(k)))
m = re.search(r'<meta name="description" content="([^"]*)"', x)
print("meta desc:", (m.group(1)[:180] if m else "none"))
t = re.search(r"<title>([^<]*)</title>", x)
print("title:", (t.group(1) if t else "none"))
