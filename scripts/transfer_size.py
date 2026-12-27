# -*- coding: utf-8 -*-
"""What a crawler actually downloads: coding, transfer bytes, decoded bytes."""
import urllib.request

URL = "https://reewii.com/?cb=9"
for enc in ("identity", "gzip", "br"):
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (compatible; GPTBot/1.0)",
                                               "Accept-Encoding": enc, "Cache-Control": "no-cache"})
    r = urllib.request.urlopen(req, timeout=120)
    raw = r.read()
    print("accept-encoding=%-9s status %s coding=%s transfer=%8d bytes" %
          (enc, r.status, r.headers.get("Content-Encoding"), len(raw)))

req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0", "Accept-Encoding": "gzip"})
r = urllib.request.urlopen(req, timeout=120)
import gzip
dec = gzip.decompress(r.read())
print("decoded chars:", len(dec.decode("utf-8", "replace")))
print("server:", r.headers.get("Server"), "| cache:", r.headers.get("X-Cache") or r.headers.get("Cf-Cache-Status"))
