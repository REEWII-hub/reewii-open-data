# -*- coding: utf-8 -*-
"""List collection handles referenced by the style hub page/section (so aliases can be
repointed instead of left as redirects inside a page body)."""
import http.client, io, json, ssl, re

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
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
print("style-related asset keys:")
for k in keys:
    if "style" in k.lower():
        print("  ", k)

ALIAS = ["japandi", "boho-furniture", "contemporary", "mid-century-modern", "glam-sofas"]
for key in [k for k in keys if "style" in k.lower() and k.endswith(".liquid")]:
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
    val = json.loads(C.getresponse().read().decode())["asset"]["value"]
    hits = [a for a in ALIAS if re.search(r"collections/%s\b" % re.escape(a), val)]
    print("%-46s len=%-6d alias-refs=%s" % (key, len(val), hits))
