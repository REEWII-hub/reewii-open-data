# -*- coding: utf-8 -*-
"""Dump the price-rendering part of the card snippets used by collection grids."""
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

FILES = ["snippets/product-card.liquid", "snippets/price.liquid",
         "sections/main-collection-product-grid.liquid", "blocks/price.liquid",
         "snippets/product-card-options.liquid"]
for k in FILES:
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, k), headers=H)
    r = C.getresponse(); body = r.read()
    if r.status != 200:
        print("ERR", k, r.status); continue
    v = json.loads(body.decode())["asset"].get("value") or ""
    name = k.replace("/", "_")
    io.open(OUT + "\\" + name, "w", encoding="utf-8").write(v)
    print("%-46s %6d bytes -> dist\\%s" % (k, len(v), name))
    for i, ln in enumerate(v.splitlines(), 1):
        if re.search(r"compare_at|price_varies|sale|badge|discount|render 'price'|render \"price\"", ln, re.I):
            print("   L%-4d %s" % (i, ln.strip()[:150]))
