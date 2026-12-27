# -*- coding: utf-8 -*-
"""Fetch storefront HTML through the fixed US proxy and report the robots meta."""
import http.client, ssl, re, sys

CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:134.0) Gecko/20100101 Firefox/134.0")
HDR = {
    "User-Agent": UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Upgrade-Insecure-Requests": "1",
    "Connection": "close",
}

handles = sys.argv[1:] or ["bedroom", "kitchen-knives", "sofas", "nightstands", "fall-decor"]
for h in handles:
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=120)
    C.set_tunnel("reewii.com", 443)
    C.request("GET", "/collections/%s?probe=%s" % (h, "r1"), headers=HDR)
    r = C.getresponse()
    body = r.read().decode("utf-8", "ignore")
    robots = re.findall(r'<meta\s+name=["\']robots["\'][^>]*>', body, re.I)
    title = (re.search(r"<title>(.*?)</title>", body, re.S) or [None, ""])[1].strip()[:60]
    print("%-16s HTTP %s  bytes %-7s title=%s  robots=%s"
          % (h, r.status, len(body), title, robots or "NONE"))
