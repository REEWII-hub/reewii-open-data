# -*- utf-8 -*-
"""Why some big collections render no Quick answer block: check metafield + live markup."""
import io, json, os, re, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

def api_key():
    for line in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig"):
        if line.strip().startswith("FIRECRAWL_API_KEY"):
            return line.split("=", 1)[1].strip()
    raise SystemExit("no key")

KEY = api_key()
OP = urllib.request.build_opener(urllib.request.ProxyHandler({"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
Q = """query($h: String!) { collections(first: 1, query: $h) { nodes { handle title
      ab: metafield(namespace: "custom", key: "answer_block") { value }
      note: metafield(namespace: "custom", key: "answer_note") { value } } } }"""

for h in ["home-decor-shop", "shop-living-room", "big-sale", "bedroom"]:
    c = gql(Q, {"h": "handle:" + h})["collections"]["nodes"][0]
    ab = (c.get("ab") or {}).get("value")
    print("%-18s answer_block %s" % (h, ("len %d" % len(ab)) if ab else "NULL"))
    body = json.dumps({"url": "https://reewii.com/collections/%s?cb=%d" % (h, int(time.time())),
                       "formats": ["rawHtml"], "onlyMainContent": False}).encode()
    try:
        req = urllib.request.Request("https://api.firecrawl.dev/v2/scrape", data=body,
                                     headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
        d = json.loads(OP.open(req, timeout=180).read().decode())
        x = (d.get("data") or {}).get("rawHtml") or ""
        print("    live rw-aba %d | suffix %s | faq block %d" % (x.count("rw-aba"),
              (re.search(r"theme-template-suffix-([a-z0-9-]*)", x) or [None, "?"])[1], x.count("rw-collection-faq")))
    except Exception as e:
        print("    ERR", e)
    time.sleep(2)
