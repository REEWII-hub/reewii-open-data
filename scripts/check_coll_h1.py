# -*- coding: utf-8 -*-
"""Check H1 count for named collection handles via Firecrawl markdown."""
import json, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import ENV

op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": "http://127.0.0.1:7890",
                                                              "https": "http://127.0.0.1:7890"}))
for h in sys.argv[1:]:
    url = "https://reewii.com/collections/%s?cb=%d" % (h, int(time.time()) % 9931)
    payload = json.dumps({"url": url, "formats": ["markdown"], "onlyMainContent": False}).encode()
    md = json.loads(op.open(urllib.request.Request("https://api.firecrawl.dev/v2/scrape", data=payload,
                                                  headers={"Authorization": "Bearer " + ENV["FIRECRAWL_API_KEY"],
                                                           "Content-Type": "application/json"}), timeout=120).read())["data"]["markdown"]
    h1s = [l[2:].strip()[:60] for l in md.split("\n") if l.startswith("# ")]
    print("%-18s %s" % (h, h1s or "NO H1"))
