# -*- utf-8 -*-
"""Check the live meta description of a PDP."""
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
    return (json.loads(op.open(r, timeout=60).read()).get("data") or {}).get("rawHtml") or ""


for u in sys.argv[1:]:
    h = fetch(u)
    md = re.search(r'<meta name="description" content="([^"]*)"', h)
    og = re.search(r'<meta property="og:description" content="([^"]*)"', h)
    print(u)
    print("  meta desc:", (md.group(1)[:200] if md else None))
    print("  og desc  :", (og.group(1)[:200] if og else None))
