# -*- coding: utf-8 -*-
"""Sample titles for the remaining copy batches."""
import http.client, io, json, ssl, sys

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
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
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}

GROUP = sys.argv[1] if len(sys.argv) > 1 else "a"
HANDLES = {
 "a": ["christmas-stocking-holders", "canning", "specialty-cookware", "mixers", "fondue",
       "lids", "steamers", "electric-kettles", "meat-grinders", "lunch-boxes",
       "pots-pans", "toaster-oven-cookware", "tea-kettles", "ice-makers", "griddles",
       "cooktops", "appliance-cooktops-ovens", "appliance-juicers-ice-makers", "juicers",
       "iced-tea-machines"],
 "b": ["fall-wreaths", "fall-bed-throws", "fall-party-banners", "christmas-pillows-throws",
       "au-gratin-pans", "fall-kitchen-textiles", "fall-dish-cloths-dish-towels",
       "fall-artificial-trees", "outdoor-doormats", "fall-table-runners",
       "tagines", "fall-party-centerpieces", "ice-cream-machines", "espresso-machines",
       "food-sanitizer", "combination-water-boilers-warmers", "thanksgiving-decor",
       "fall-front-door"],
}[GROUP]

Q = """query($h:String!){ collectionByHandle(handle:$h){ id title productsCount{count}
  products(first:10){ nodes{ title productType } } } }"""

out = {}
for h in HANDLES:
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H,
              body=json.dumps({"query": Q, "variables": {"h": h}}))
    r = json.loads(C.getresponse().read().decode())
    c = (r.get("data") or {}).get("collectionByHandle")
    if not c:
        print("MISSING", h, json.dumps(r)[:100]); continue
    out[h] = {"id": c["id"], "title": c["title"], "n": c["productsCount"]["count"],
              "items": [p["title"] for p in c["products"]["nodes"]]}
    print("=" * 88)
    print(h, "|", c["title"], "| n =", c["productsCount"]["count"])
    for t in out[h]["items"]:
        print("   ", t[:82])

io.open(ROOT + r"\reewii-open-data\dist\batch4_%s.json" % GROUP, "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))
