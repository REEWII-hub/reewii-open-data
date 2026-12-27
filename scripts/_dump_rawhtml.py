# -*- utf-8 -*-
"""Save a page's rawHtml (via Firecrawl v2) to dist/<name>.html and print structural hints."""
import io, json, re, sys, time, urllib.request

def api_key():
    for line in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig"):
        if line.strip().startswith("FIRECRAWL_API_KEY"):
            return line.split("=", 1)[1].strip()
    raise SystemExit("no key")

KEY = api_key()
OP = urllib.request.build_opener(urllib.request.ProxyHandler({"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
url, name = sys.argv[1], sys.argv[2]
body = json.dumps({"url": url, "formats": ["rawHtml"], "onlyMainContent": False}).encode()
req = urllib.request.Request("https://api.firecrawl.dev/v2/scrape", data=body,
                             headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
d = json.loads(OP.open(req, timeout=180).read().decode())
x = (d.get("data") or {}).get("rawHtml") or ""
io.open("dist/%s.html" % name, "w", encoding="utf-8").write(x)
print("saved dist/%s.html" % name, len(x))
for tag in ["<h1", "<h2", "rw-chero", "rw-collection-hero", "collection-title", "banner"]:
    print("  %-22s %d" % (tag, x.count(tag)))
