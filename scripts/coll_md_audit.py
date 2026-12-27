# -*- utf-8 -*-
"""Firecrawl markdown audit for collection pages: word count, headings, FAQ presence."""
import json, os, re, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

PROXY = "http://127.0.0.1:7890"
KEY = [l.split("=", 1)[1].strip() for l in open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines() if l.startswith("FIRECRAWL_API_KEY=")][0]
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))


def scrape(url):
    body = json.dumps({"url": url, "formats": ["markdown"], "onlyMainContent": True}).encode()
    req = urllib.request.Request("https://api.firecrawl.dev/v2/scrape", data=body, method="POST",
                                 headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    for _ in range(4):
        try:
            d = json.loads(op.open(req, timeout=180).read().decode())
            if d.get("success"):
                return d["data"].get("markdown", "")
        except Exception as e:
            print("  retry:", str(e)[:80]); time.sleep(12)
    return ""


handles = sys.argv[1:] or ["outdoor", "bedroom", "living-room"]
for h in handles:
    md = scrape("https://reewii.com/collections/%s" % h)
    lines = md.splitlines()
    h1 = [l for l in lines if l.startswith("# ")]
    h2 = [l for l in lines if l.startswith("## ")]
    words = len(re.findall(r"[A-Za-z0-9']+", md))
    faq = [h for h in h2 if re.search(r"faq|frequent|question", h, re.I)]
    print("%-20s chars %6d words %5d | H1 %d | H2 %2d | FAQ-heading %s" % (h, len(md), words, len(h1), len(h2), faq or "none"))
    print("   H1:", h1[:2])
    for hd in faq[:1]:
        i = lines.index(hd)
        print("   FAQ sample:", " / ".join(x.strip("*- ")[:70] for x in lines[i + 1:i + 6]))
    time.sleep(6)
