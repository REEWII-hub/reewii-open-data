# -*- utf-8 -*-
"""Check that a given phrase renders on a collection page (Firecrawl markdown)."""
import json, os, sys, time, urllib.request

KEY = [l.split("=", 1)[1].strip() for l in open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines() if l.startswith("FIRECRAWL_API_KEY=")][0]
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))


def scrape(url):
    body = json.dumps({"url": url, "formats": ["markdown"], "onlyMainContent": True}).encode()
    req = urllib.request.Request("https://api.firecrawl.dev/v2/scrape", data=body, method="POST",
                                 headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    for _ in range(3):
        try:
            d = json.loads(op.open(req, timeout=120).read().decode())
            if d.get("success"):
                return d["data"].get("markdown", "")
        except Exception as e:
            print("retry", str(e)[:60]); time.sleep(8)
    return ""


handles = sys.argv[1].split(",")
needles = sys.argv[2:]
for h in handles:
    md = scrape("https://reewii.com/collections/%s" % h)
    print("%-16s chars %6d -> %s" % (h, len(md), {n: md.count(n) for n in needles}))
    time.sleep(5)
