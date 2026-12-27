# -*- coding: utf-8 -*-
"""Show how the style hub sections actually reference collections (raw contexts)."""
import http.client, io, json, re, ssl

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

for key in ["sections/page-style-hub.liquid", "sections/page-shop-by-style.liquid"]:
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
    v = json.loads(C.getresponse().read().decode())["asset"]["value"]
    io.open(ROOT + r"\reewii-open-data\dist" + "\\" + key.replace("/", "_"), "w",
            encoding="utf-8").write(v)
    print("=" * 70)
    print(key, len(v))
    for alias in ["japandi", "contemporary", "mid-century-modern", "boho-furniture", "glam"]:
        hits = [m.start() for m in re.finditer(re.escape(alias), v)]
        print("  %-20s hits=%d" % (alias, len(hits)))
        for h in hits[:2]:
            print("      ...", v[max(0, h - 80):h + 60].replace("\n", " "))
