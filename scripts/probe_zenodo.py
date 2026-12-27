# -*- coding: utf-8 -*-
"""Can this machine reach zenodo now? What state is the record in?"""
import json, socket, urllib.request

for host in ("zenodo.org", "api.zenodo.org", "doi.org"):
    try:
        print(host, "->", socket.gethostbyname(host))
    except Exception as e:
        print(host, "DNS FAIL", e)

for u in ("https://zenodo.org/api/records/25243603",
          "https://zenodo.org/records/25243603"):
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
        r = urllib.request.urlopen(req, timeout=25)
        body = r.read()[:400]
        print(u, r.status, len(body), body[:200])
    except Exception as e:
        print(u, "ERR", str(e)[:160])
