# -*- coding: utf-8 -*-
"""Fetch a collection page through the US proxy and look for the related-collections block."""
import http.client, re, ssl, sys

CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
HDR = {"User-Agent": UA,
       "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
       "Accept-Language": "en-US,en;q=0.9",
       "Upgrade-Insecure-Requests": "1",
       "Sec-Fetch-Dest": "document", "Sec-Fetch-Mode": "navigate",
       "Sec-Fetch-Site": "none", "Sec-Fetch-User": "?1",
       "Cache-Control": "no-cache"}

paths = sys.argv[1:] or ["/collections/boho-bedroom-furniture", "/collections/fall-decor",
                         "/collections/cleaning-supplies"]
for p in paths:
    host = "reewii.com"
    c = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90)
    c.set_tunnel(host, 443)
    c.request("GET", p, headers=HDR)
    r = c.getresponse()
    body = r.read().decode("utf-8", "ignore")
    print("\n=== %s -> %s  bytes=%d" % (p, r.status, len(body)))
    if r.status != 200:
        continue
    if "rw-rel__grid" in body:
        seg = body.split('class="rw-rel__grid"')[1][:1400]
        links = re.findall(r'href="(/collections/[^"]+)"', seg)
        print("  related block FOUND, links:", links[:12])
        print("  total /collections/ links on page:", len(set(re.findall(r'href="(/collections/[^"]+)"', body))))
    elif "rw-rel" in body:
        print("  rw-rel classes present but grid missing")
    else:
        print("  related block ABSENT")
