# -*- coding: utf-8 -*-
"""Inspect the product's real price/compare-at structure + the theme's global sale-label setting."""
import http.client, io, json, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = ROOT + r"\reewii-open-data\dist"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}

Q = {"query": """query($q:String!){ products(first:1, query:$q){
  nodes{ id handle title totalInventory
    priceRangeV2{ minVariantPrice{amount} maxVariantPrice{amount} }
    compareAtPriceRange{ minVariantCompareAtPrice{amount} maxVariantCompareAtPrice{amount} }
    variants(first:30){ nodes{ id title price compareAtPrice availableForSale inventoryQuantity } } } } }""",
     "variables": {"q": "handle:3-pieces-coffee-table-set-for-living-room-2-tier-round-rattan-coffee-end-side-table-boho-living-room-table-set-office"}}
C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H, body=json.dumps(Q))
p = json.loads(C.getresponse().read().decode())["data"]["products"]["nodes"]
if not p:
    print("product not found by handle")
else:
    p = p[0]
    print("title:", p["title"])
    print("inv:", p["totalInventory"])
    print("range:", p["priceRangeV2"], p["compareAtPriceRange"])
    for v in p["variants"]["nodes"]:
        print("   variant %-28s price=%-8s compare=%-8s avail=%s qty=%s"
              % (v["title"][:28], v["price"], v["compareAtPrice"], v["availableForSale"], v["inventoryQuantity"]))

# 全局设置里的 sale label / 促销角标
C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=config/settings_data.json" % (API, THEME), headers=H)
sd = json.loads(C.getresponse().read().decode())["asset"]["value"]
io.open(OUT + r"\settings_data.now.json", "w", encoding="utf-8").write(sd)
s = json.loads(sd)
cur = s.get("current", s)
for k in sorted(cur):
    if "sale" in k.lower() or "badge" in k.lower() or "label" in k.lower() or "promo" in k.lower():
        print("setting", k, "=", json.dumps(cur[k], ensure_ascii=False)[:160])
