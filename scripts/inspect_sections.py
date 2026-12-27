# -*- coding: utf-8 -*-
"""Inspect sections that may render product prices without compare-at (items list, room hub, fall row)."""
import http.client, io, json, ssl, re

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

FILES = ["sections/section-items-list.liquid", "sections/fall-product-row.liquid",
         "sections/room-collection-hub.liquid", "sections/fall-price-tiles.liquid",
         "snippets/rw-side-product-item.liquid", "sections/fall-product-row-auto.liquid"]
for k in FILES:
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, k), headers=H)
    r = C.getresponse(); body = r.read()
    if r.status != 200:
        print("MISSING", k); continue
    v = json.loads(body.decode())["asset"].get("value") or ""
    io.open(OUT + "\\" + k.replace("/", "_"), "w", encoding="utf-8").write(v)
    prints = [l.strip() for l in v.splitlines() if re.search(r"\|\s*money|compare_at|render 'product-card'|rw-promo-badges|product\.price", l)]
    print("\n=== %s (%d B) ===" % (k, len(v)))
    for l in prints[:14]:
        print("   ", l[:150])
