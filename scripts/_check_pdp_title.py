# -*- utf-8 -*-
"""Fetch a product page via Firecrawl rawHtml and print the <title> plus og:title."""
import io, json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import ENV
KEY = ENV["FIRECRAWL_API_KEY"]
PROXY = "http://127.0.0.1:7890"


def fetch(url):
    body = json.dumps({"url": url, "formats": ["rawHtml"], "onlyMainContent": False}).encode()
    r = urllib.request.Request("https://api.firecrawl.dev/v2/scrape", data=body,
                               headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    op = urllib.request.build_opener(urllib.request.ProxyHandler({"https": PROXY, "http": PROXY}))
    d = json.loads(op.open(r, timeout=60).read())
    return (d.get("data") or {}).get("rawHtml") or ""


for u in sys.argv[1:]:
    h = fetch(u)
    t = re.search(r"<title>([\s\S]*?)</title>", h)
    og = re.search(r'property="og:title" content="([^"]*)"', h)
    print(u)
    print("  chars", len(h), "| title", repr(re.sub(r"\s+", " ", t.group(1)) if t else None))
    print("  og   ", repr(og.group(1) if og else None))
