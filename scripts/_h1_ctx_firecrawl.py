# -*- coding: utf-8 -*-
"""Fetch HTML through Firecrawl and list every <h1> with context (storefront is 429-blocked)."""
import io, json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import ENV

PROXY = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))
for url in sys.argv[1:]:
    payload = json.dumps({"url": url, "formats": ["html"], "onlyMainContent": False}).encode()
    r = json.loads(op.open(urllib.request.Request("https://api.firecrawl.dev/v2/scrape", data=payload,
                                                  headers={"Authorization": "Bearer " + ENV["FIRECRAWL_API_KEY"],
                                                           "Content-Type": "application/json"}), timeout=120).read())
    html = r["data"]["html"]
    name = re.sub(r"[^a-z0-9]+", "_", url.split("//")[1])[:60]
    io.open(os.path.join("dist", "html_%s.html" % name), "w", encoding="utf-8").write(html)
    print("==", url, "chars", len(html))
    for m in re.finditer(r"<h1[\s>][\s\S]{0,300}?</h1>", html, flags=re.I):
        pre = re.sub(r"\s+", " ", html[max(0, m.start() - 300):m.start()])[-170:]
        print("   h1:", re.sub(r"\s+", " ", m.group(0))[:140])
        print("      before:", pre)
