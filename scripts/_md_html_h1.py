# -*- utf-8 -*-
"""Firecrawl html scrape: count h1 tags and title text on collection pages."""
import json, re, sys, time, urllib.request

KEY = [l.split("=", 1)[1].strip() for l in open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines() if l.startswith("FIRECRAWL_API_KEY=")][0]
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))


def scrape(url):
    body = json.dumps({"url": url, "formats": ["html"], "onlyMainContent": False}).encode()
    req = urllib.request.Request("https://api.firecrawl.dev/v2/scrape", data=body, method="POST",
                                 headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    for _ in range(3):
        try:
            d = json.loads(op.open(req, timeout=150).read().decode())
            if d.get("success"):
                return d["data"].get("html") or d["data"].get("rawHtml") or ""
        except Exception as e:
            print("retry", str(e)[:60]); time.sleep(10)
    return ""


for url in sys.argv[1:]:
    h = scrape(url)
    m = re.findall(r"<h1[^>]*>(.*?)</h1>", h, re.S)
    clean = [re.sub(r"<[^>]+>", " ", x).strip()[:60] for x in m]
    print("%-52s chars %7d | h1 %d %s" % (url.split('reewii.com')[-1], len(h), len(m), clean))
    time.sleep(6)
