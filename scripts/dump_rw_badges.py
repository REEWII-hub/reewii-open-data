# -*- coding: utf-8 -*-
"""List custom rw-* assets and show rw-promo-badges (custom promo badge snippet)."""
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

C.request("GET", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), headers=H)
keys = [a["key"] for a in json.loads(C.getresponse().read().decode())["assets"]]
print("rw-* assets:")
for k in sorted(keys):
    if re.search(r"/rw-", k):
        print("  ", k)

for k in ["snippets/rw-promo-badges.liquid"]:
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, k), headers=H)
    v = json.loads(C.getresponse().read().decode())["asset"].get("value") or ""
    io.open(OUT + r"\snippets_rw-promo-badges.liquid", "w", encoding="utf-8").write(v)
    print("\n=== %s (%d bytes) ===" % (k, len(v)))
    print(v[:4000])
