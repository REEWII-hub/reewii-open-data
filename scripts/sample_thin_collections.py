# -*- coding: utf-8 -*-
"""Sample products for the high-value thin collections so copy can be grounded in real items."""
import http.client, io, json, ssl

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

HANDLES = ["leather-sofas", "fabric-sofas", "velvet-sofas", "faux-leather-sofa", "sofa-slipcovers",
           "bar-serving-carts", "bar-cabinets", "wine-cabinets", "holiday", "party-supplies",
           "jar-candles", "christmas-stockings", "christmas-tree-skirts", "artificial-plants",
           "diffusers", "candlestick-holders"]

Q = """query($h:String!){ collectionByHandle(handle:$h){ id title
  productsCount{count}
  products(first:10){ nodes{ title productType priceRangeV2{minVariantPrice{amount}} } } } }"""

out = {}
for h in HANDLES:
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H,
              body=json.dumps({"query": Q, "variables": {"h": h}}))
    r = json.loads(C.getresponse().read().decode())
    c = (r.get("data") or {}).get("collectionByHandle")
    if not c:
        print("MISSING", h, json.dumps(r)[:120]); continue
    out[h] = {"id": c["id"], "title": c["title"], "n": c["productsCount"]["count"],
              "items": [(p["title"][:70], p["productType"], p["priceRangeV2"]["minVariantPrice"]["amount"])
                        for p in c["products"]["nodes"]]}
    print("=" * 88)
    print(h, "|", c["title"], "| n =", c["productsCount"]["count"])
    for t, ty, pr in out[h]["items"]:
        print("   %-58s | %-22s | %s" % (t, ty, pr))

io.open(ROOT + r"\reewii-open-data\dist\thin_collection_samples.json", "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))
