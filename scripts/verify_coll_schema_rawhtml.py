# -*- utf-8 -*-
"""Verify collection pages: exactly one FAQPage, one CollectionPage, one H1, live meta description."""
import io, json, re, sys, time, urllib.error, urllib.request

def api_key():
    for line in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig"):
        if line.strip().startswith("FIRECRAWL_API_KEY"):
            return line.split("=", 1)[1].strip()
    raise SystemExit("no key")

KEY = api_key()
PROXY = urllib.request.ProxyHandler({"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"})
OP = urllib.request.build_opener(PROXY)


def raw(url):
    body = json.dumps({"url": url, "formats": ["rawHtml"], "onlyMainContent": False}).encode()
    for attempt in range(3):
        try:
            req = urllib.request.Request("https://api.firecrawl.dev/v2/scrape", data=body,
                                         headers={"Content-Type": "application/json",
                                                  "Authorization": "Bearer " + KEY})
            d = json.loads(OP.open(req, timeout=180).read().decode())
            return (d.get("data") or {}).get("rawHtml") or ""
        except Exception as e:
            print("   retry", attempt, e, flush=True)
            time.sleep(10)
    return ""


HANDLES = sys.argv[1:]
rows = []
for h in HANDLES:
    # Shopify's CDN caches collection HTML; without a cache-buster a theme edit looks
    # like it never took effect (living-room read as 0 H1 for an hour after the fix).
    url = "https://reewii.com/collections/%s?cb=%d" % (h, int(time.time()))
    x = raw(url)
    if not x:
        print("%-28s FETCH FAILED" % h); continue
    m = re.search(r'<meta name="description" content="([^"]*)"', x)
    desc = m.group(1) if m else ""
    r = {"handle": h,
         "FAQPage": x.count("FAQPage"), "Question": x.count('"Question"'),
         "CollectionPage": x.count("CollectionPage"), "BreadcrumbList": x.count("BreadcrumbList"),
         "h1": x.count("<h1"), "faq_block": x.count("rw-collection-faq"),
         "desc_len": len(desc), "desc": desc[:150]}
    rows.append(r)
    print("%-28s FAQPage %d Q %d Coll %d BC %d h1 %d | desc %d %s" %
          (h, r["FAQPage"], r["Question"], r["CollectionPage"], r["BreadcrumbList"], r["h1"], r["desc_len"], desc[:80]))
    time.sleep(2)

io.open("dist/coll_schema_rawhtml.json", "a", encoding="utf-8").write(json.dumps(rows, ensure_ascii=False) + "\n")
