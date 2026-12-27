# -*- utf-8 -*-
"""Measure rendered text depth of the biggest collections (markdown is fine for visible words)."""
import io, json, re, sys, time, urllib.request

def api_key():
    for line in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig"):
        if line.strip().startswith("FIRECRAWL_API_KEY"):
            return line.split("=", 1)[1].strip()
    raise SystemExit("no key")

KEY = api_key()
OP = urllib.request.build_opener(urllib.request.ProxyHandler({"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
H = ["furniture", "bedroom-furniture", "lighting", "big-sale", "home-decor-shop", "bedroom", "shop-living-room", "outdoor", "sofas", "beds", "chairs", "tables"]
rows = []
for h in H:
    url = "https://reewii.com/collections/%s?cb=%d" % (h, int(time.time()))
    body = json.dumps({"url": url, "formats": ["markdown"], "onlyMainContent": True}).encode()
    try:
        req = urllib.request.Request("https://api.firecrawl.dev/v2/scrape", data=body,
                                     headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
        d = json.loads(OP.open(req, timeout=180).read().decode())
        md = (d.get("data") or {}).get("markdown") or ""
    except Exception as e:
        print(h, "ERR", e); continue
    # strip the product-grid noise: count words in the first 60 lines (editorial area)
    lines = [l for l in md.splitlines() if l.strip()]
    words = len(re.findall(r"\w+", md))
    head = " ".join(lines[:40])
    rows.append({"handle": h, "words": words, "lines": len(lines), "has_faq": md.count("?")})
    print("%-18s words %5d lines %4d | head: %s" % (h, words, len(lines), head[:110]))
    time.sleep(2)
io.open("dist/coll_depth.json", "w", encoding="utf-8").write(json.dumps(rows, ensure_ascii=False, indent=1))
