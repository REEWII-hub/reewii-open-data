# -*- utf-8 -*-
"""Fetch via Firecrawl with rawHtml format to keep JSON-LD, then count markers."""
import io, json, os, re, sys, urllib.request

def api_key():
    p = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
    for line in io.open(p, encoding="utf-8-sig"):
        if line.strip().startswith("FIRECRAWL_API_KEY"):
            return line.split("=", 1)[1].strip()
    raise SystemExit("no key")

URL = sys.argv[1]
key = api_key()
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
body = json.dumps({"url": URL, "formats": ["rawHtml"], "onlyMainContent": False}).encode()
req = urllib.request.Request("https://api.firecrawl.dev/v1/scrape", data=body,
                             headers={"Content-Type": "application/json", "Authorization": "Bearer " + key})
r = None
for ep in ("https://api.firecrawl.dev/v2/scrape", "https://api.firecrawl.dev/v1/scrape"):
    try:
        r = op.open(req.__class__(ep, data=body, headers=req.headers), timeout=180)
        break
    except urllib.error.HTTPError as e:
        print(ep, "HTTP", e.code, e.read().decode("utf-8", "replace")[:200])
if r is None:
    raise SystemExit(1)
d = json.loads(r.read().decode())
x = (d.get("data") or {}).get("rawHtml") or ""
print("len", len(x))
for k in ["FAQPage", '"Question"', "acceptedAnswer", "CollectionPage", "BreadcrumbList", "<h1", "rw-collection-faq"]:
    print("  %-16s %d" % (k, x.count(k)))
m = re.search(r'<meta name="description" content="([^"]*)"', x)
print("meta desc:", (m.group(1)[:180] if m else "none"))
