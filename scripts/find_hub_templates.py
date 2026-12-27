# -*- coding: utf-8 -*-
"""Find which collection templates use room-collection-hub / fall-product-row, then list their URLs."""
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

def get(k):
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, k), headers=H)
    return json.loads(C.getresponse().read().decode())["asset"].get("value") or ""

TARGETS = ["room-collection-hub", "fall-product-row", "fall-product-row-auto", "style-collection-hub"]
hits = {}
for k in keys:
    if not k.endswith(".json"): continue
    v = get(k)
    for t in TARGETS:
        if '"type": "%s"' % t in v or '"type":"%s"' % t in v:
            hits.setdefault(t, []).append(k)
for t in TARGETS:
    print(t, "->", hits.get(t, []))

# 找出这些模板对应的集合 handle（模板名 collection.<suffix>.json）
for t in ["room-collection-hub", "fall-product-row", "style-collection-hub"]:
    for k in hits.get(t, []):
        m = re.match(r"templates/collection\.(.+)\.json$", k)
        print("   ", t, "template suffix:", m.group(1) if m else "(not a collection template)")
