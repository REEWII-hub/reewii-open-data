# -*- coding: utf-8 -*-
"""Inspect response headers for /llms.txt and /llms-full.txt (who serves them)."""
import urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
for u in ("https://reewii.com/llms.txt", "https://reewii.com/llms-full.txt"):
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    o2 = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)
    try:
        r = o2.open(req, timeout=60)
        print("==", u, r.status)
    except Exception as e:
        print("==", u, "status err:", e)
        continue
    for k, v in r.getheaders():
        print("   %s: %s" % (k, v[:200]))
    body = r.read(400).decode("utf-8", "replace")
    print("   head:", body[:200].replace("\n", " "))
