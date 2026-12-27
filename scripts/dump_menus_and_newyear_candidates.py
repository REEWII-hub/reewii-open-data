# -*- coding: utf-8 -*-
"""Dump menus; then find genuinely New-Year-appropriate products to rebuild new-year-2027."""
import http.client, io, json, os, ssl, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
DIST = os.path.join(ROOT, "reewii-open-data", "dist")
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
        print("GQL ERROR", json.dumps(d["errors"])[:400])
    return d


d = gql("""{ menus(first:20){ nodes{ handle title items{ title url type
  items{ title url type items{ title url } } } } } }""", {})
for m in d["data"]["menus"]["nodes"]:
    if m["handle"] not in ("main-menu", "seasonal", "holidays-1", "shop-by-style", "shop-by-room"):
        continue
    print("\n== menu", m["handle"], "|", m["title"])
    for it in m["items"]:
        print("   -", it["title"], "->", it["url"])
        for sub in it.get("items") or []:
            print("       .", sub["title"], "->", sub["url"])

# ---- candidate products for New Year 2027 ----
CAND = """query($q:String!, $c:String){
  products(first:50, after:$c, query:$q){
    pageInfo{hasNextPage endCursor}
    nodes{ id handle title productType
           priceRangeV2{ minVariantPrice{ amount } }
           featuredImage{ url } }
  } }"""

queries = [
    'title:*party*', 'title:*balloon*', 'title:*celebrat*', 'title:*champagne*',
    'title:*confetti*', 'title:*noisemaker*',
]
found = {}
for q in queries:
    d = gql(CAND, {"q": q, "c": None})
    nodes = ((d.get("data") or {}).get("products") or {}).get("nodes") or []
    print("\nquery %-22s -> %d" % (q, len(nodes)))
    for n in nodes[:12]:
        print("    %-14s %-8s %s" % (n["productType"][:14], n["priceRangeV2"]["minVariantPrice"]["amount"],
                                     n["title"][:74]))
        found[n["handle"]] = n
    time.sleep(0.2)

json.dump({k: {"title": v["title"], "type": v["productType"], "price": v["priceRangeV2"]["minVariantPrice"]["amount"]}
           for k, v in found.items()},
          io.open(os.path.join(DIST, "newyear-candidates.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("\ncandidates:", len(found))
