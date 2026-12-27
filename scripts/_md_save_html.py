# -*- utf-8 -*-
"""Save a Firecrawl html scrape locally for offline inspection."""
import json, os, sys, time, urllib.request

KEY = [l.split("=", 1)[1].strip() for l in open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines() if l.startswith("FIRECRAWL_API_KEY=")][0]
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
url, out = sys.argv[1], sys.argv[2]
body = json.dumps({"url": url, "formats": ["html"], "onlyMainContent": False}).encode()
req = urllib.request.Request("https://api.firecrawl.dev/v2/scrape", data=body, method="POST",
                             headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
for _ in range(3):
    try:
        d = json.loads(op.open(req, timeout=150).read().decode())
        if d.get("success"):
            h = d["data"].get("html") or ""
            open(out, "w", encoding="utf-8", errors="ignore").write(h)
            print("saved", out, len(h)); break
    except Exception as e:
        print("retry", str(e)[:60]); time.sleep(10)
