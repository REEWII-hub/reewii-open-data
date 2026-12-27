# -*- coding: utf-8 -*-
"""Check whether the heaviest homepage sections already lazy-load their images."""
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
TARGETS = [k for k in keys if k.startswith("sections/") and any(
    t in k for t in ["section-collections-list", "promotional-collections", "section-items-list",
                     "collection-list", "featured-collection", "promotion-grid"])]
print("sections to check:", len(TARGETS))
for k in TARGETS:
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, k), headers=H)
    v = json.loads(C.getresponse().read().decode())["asset"]["value"]
    imgs = len(re.findall(r"<img\b", v))
    lazy = len(re.findall(r'loading\s*[:=]\s*["\']?lazy', v))
    async_ = len(re.findall(r'decoding\s*[:=]\s*["\']?async', v))
    pre = len(re.findall(r'preload', v))
    print("%-46s img=%-4d lazy=%-4d async=%-4d preload=%d" % (k, imgs, lazy, async_, pre))
