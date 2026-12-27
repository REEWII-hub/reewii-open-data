# -*- utf-8 -*-
"""Check a live article page: sizing block rendered, meta description source, FAQ schema intact."""
import io, json, re, sys, time, urllib.request

def api_key():
    for line in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig"):
        if line.strip().startswith("FIRECRAWL_API_KEY"):
            return line.split("=", 1)[1].strip()
    raise SystemExit("no key")

KEY = api_key()
OP = urllib.request.build_opener(urllib.request.ProxyHandler({"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
for url in sys.argv[1:]:
    body = json.dumps({"url": url + ("?cb=%d" % int(time.time())), "formats": ["rawHtml"], "onlyMainContent": False}).encode()
    req = urllib.request.Request("https://api.firecrawl.dev/v2/scrape", data=body,
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    d = json.loads(OP.open(req, timeout=180).read().decode())
    x = (d.get("data") or {}).get("rawHtml") or ""
    m = re.search(r'<meta name="description" content="([^"]*)"', x)
    t = re.search(r"<title>([^<]*)</title>", x)
    print(url)
    print("  len", len(x), "| h1", x.count("<h1"), "| FAQPage", x.count("FAQPage"), "| BlogPosting", x.count("BlogPosting"))
    print("  sizing block:", x.count("rw-sizing-refs"), "| links to /pages:", len(re.findall(r'href="/pages/', x)))
    print("  title:", (t.group(1)[:110] if t else "none"))
    print("  desc:", (m.group(1)[:170] if m else "none"))
