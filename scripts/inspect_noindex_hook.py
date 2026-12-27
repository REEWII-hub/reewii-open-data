# -*- coding: utf-8 -*-
"""Inspect the live theme.liquid noindex hook and two collections' seo_noindex metafield."""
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

C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=layout/theme.liquid" % (API, THEME), headers=H)
r = C.getresponse(); body = r.read().decode()
asset = json.loads(body)["asset"]["value"]
print("theme.liquid bytes:", len(asset))
for m in re.finditer(r"rw-noindex", asset):
    s = max(0, m.start() - 300); e = min(len(asset), m.end() + 400)
    print("---- context ----")
    print(asset[s:e])
print("meta robots occurrences:", len(re.findall(r'name="robots"', asset)))
for m in re.finditer(r'name="robots"', asset):
    print(">>>", repr(asset[max(0, m.start()-160):m.end()+80]))

q = """
query($h:String!){ collectionByHandle(handle:$h){ handle metafield(namespace:"custom",key:"seo_noindex"){ value type } } }
"""
for h in ["bedroom", "kitchen-knives", "furniture"]:
    payload = json.dumps({"query": q, "variables": {"h": h}})
    C.request("POST", "/admin/api/%s/graphql.json" % API, body=payload, headers=H)
    d = json.loads(C.getresponse().read().decode())
    col = (d.get("data") or {}).get("collectionByHandle") or {}
    mf = col.get("metafield")
    print(h, "->", (mf or {}).get("value"), (mf or {}).get("type"))
