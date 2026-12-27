# -*- utf-8 -*-
"""Fetch a page's raw HTML through r.jina.ai and count schema markers."""
import sys, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
url = sys.argv[1]
req = urllib.request.Request("https://r.jina.ai/" + url, headers={"X-Return-Format": "html", "User-Agent": "Mozilla/5.0"})
try:
    x = op.open(req, timeout=120).read().decode("utf-8", "replace")
except Exception as e:
    print("ERR", e); raise SystemExit(1)
print(url, "len", len(x))
for k in ["FAQPage", '"Question"', "CollectionPage", "BreadcrumbList", "Organization", "<h1", "acceptedAnswer"]:
    print("  %-16s %d" % (k, x.count(k)))
