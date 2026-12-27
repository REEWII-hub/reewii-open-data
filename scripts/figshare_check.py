# -*- coding: utf-8 -*-
import json, urllib.request
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"
for aid in ("35336998",):
    u = "https://api.figshare.com/v2/articles/%s" % aid
    try:
        d = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=60).read())
    except Exception as e:
        print(aid, "ERR", e)
        continue
    print("id", d.get("id"))
    print("title:", d.get("title"))
    print("doi:", d.get("doi"), "| version:", d.get("version"), "| published:", d.get("published_date"))
    print("url:", d.get("url_public_html") or d.get("figshare_url"))
    desc = d.get("description") or ""
    print("desc chars:", len(desc))
    print(desc[:600])
