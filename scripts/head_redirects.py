# -*- coding: utf-8 -*-
"""Follow-free HEAD check on the old collection URLs (expect 301)."""
import http.client, ssl, sys

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

PATHS = ["/collections/paper-towels", "/collections/fall-wall-mantel",
         "/collections/holiday-for-kids", "/collections/seasonal-decor",
         "/collections/storage-shoe-storage", "/collections/garment-racks",
         "/collections/japandi-home-office-desks", "/collections/new-year-2027",
         "/collections/cleaning-supplies", "/collections/dried-flowers"]


def head(host, path):
    c = http.client.HTTPSConnection(host, 443, context=CTX, timeout=40)
    c.request("HEAD", path, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    r = c.getresponse()
    return r.status, r.getheader("Location"), dict(r.getheaders())


host = sys.argv[1] if len(sys.argv) > 1 else "reewii.com"
for p in PATHS:
    try:
        st, loc, hdrs = head(host, p)
        print("%-46s %s  %s" % (p, st, loc or ""))
    except Exception as e:
        print("%-46s ERR %s" % (p, type(e).__name__))
