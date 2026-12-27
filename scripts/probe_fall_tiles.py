# -*- coding: utf-8 -*-
"""Re-check and re-apply the fall-space-tiles.liquid reference, printing sizes."""
import http.client, io, json, os, ssl, sys

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
KEY = "sections/fall-space-tiles.liquid"
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE


def conn():
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=120)
    C.set_tunnel(SHOP, 443)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    tok = json.loads(C.getresponse().read().decode())["access_token"]
    return C, {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


C, H = conn()
C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, KEY), headers=H)
r = C.getresponse()
d = json.loads(r.read().decode())
v = d["asset"]["value"]
print("bytes=%d  fall-wall-mantel=%d  fall-dried-plants=%d"
      % (len(v.encode()), v.count("fall-wall-mantel"), v.count("fall-dried-plants")))
idx = v.find("fall-wall-mantel")
print("context:", repr(v[max(0, idx - 260):idx + 120]))
print("attachment:", d["asset"].get("attachment"), "public_url:", d["asset"].get("public_url"))
