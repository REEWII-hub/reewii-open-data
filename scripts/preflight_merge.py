# -*- coding: utf-8 -*-
"""1) Which files reference the handles we plan to delete/rename?
   2) Overlap check: gifts-shop / christmas-decor / kids-furniture counts.
   3) Product search for a real New Year page."""
import http.client, io, json, os, re, ssl, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
DIST = os.path.join(ROOT, "reewii-open-data", "dist")
HANDLES = ["holiday-gifts", "seasonal-decor", "seasonal-and-holiday-holiday-decor",
           "storage-shoe-storage", "japandi-home-office-desks", "garment-racks",
           "paper-towels", "fall-wall-mantel", "holiday-for-kids", "new-year-2027"]

# --- local references
files = []
for base, _, fs in os.walk(ROOT):
    if any(x in base for x in (".git", "node_modules", ".venv")):
        continue
    for f in fs:
        if f.endswith((".json", ".liquid", ".md", ".txt", ".py")):
            files.append(os.path.join(base, f))
print("scanning %d local files for handle references" % len(files))
hits = {}
for p in files:
    try:
        t = io.open(p, encoding="utf-8", errors="ignore").read()
    except Exception:
        continue
    for h in HANDLES:
        if "/collections/" + h in t:
            hits.setdefault(h, set()).add(os.path.basename(p))
for h in HANDLES:
    print("  %-34s %s" % (h, sorted(hits.get(h, []))[:6] or "(no local template reference)"))

env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
TOK = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("GQL ERROR", json.dumps(d["errors"])[:300])
    return d


print("\n-- target collections --")
for h in ["gifts-shop", "christmas-decor", "kids-furniture", "christmas",
          "holiday-for-kids", "kids-room-decor", "seasonal-decor"]:
    d = gql("""query($h:String!){ collectionByHandle(handle:$h){ title productsCount{count} } }""", {"h": h})
    c = (d.get("data") or {}).get("collectionByHandle")
    print("  %-26s %s" % (h, (str(c["productsCount"]["count"]) + " items / " + c["title"]) if c else "MISSING"))

print("\n-- New Year product search --")
Q = """query($q:String!){ products(first:24, query:$q){ nodes{ id handle title productType
  priceRangeV2{ minVariantPrice{ amount } } } } }"""
for q in ['title:"new year"', 'title:*2027*', 'title:*flute*', 'title:*banner*',
          'title:*tableware*', 'title:*string lights*', 'title:*candle*',
          'title:*wine glass*', 'product_type:Balloons']:
    d = gql(Q, {"q": q})
    nodes = ((d.get("data") or {}).get("products") or {}).get("nodes") or []
    print("\n %-24s -> %d" % (q, len(nodes)))
    for n in nodes[:8]:
        print("    %-16s %-7s %s" % (n["productType"][:16],
                                     n["priceRangeV2"]["minVariantPrice"]["amount"], n["title"][:70]))
    time.sleep(0.2)
