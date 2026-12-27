# -*- coding: utf-8 -*-
"""Confirm the noindex hook and the metafields are in place (API-side readback)."""
import http.client, io, json, ssl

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
v = json.loads(C.getresponse().read().decode())["asset"]["value"]
print("hook present:", "rw-noindex-thin-collection" in v, "| size", len(v))
i = v.find("rw-noindex-thin-collection")
print(v[max(0, i - 120):i + 320])


def gql(q, v2):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v2}).encode(), headers=H)
    return json.loads(C.getresponse().read().decode()).get("data") or {}


Q = """query($h:String!){ collectionByHandle(handle:$h){ handle
  metafield(namespace:"custom", key:"seo_noindex"){ value type } } }"""
for h in ["kitchen-knives", "japandi-home-furniture", "boho-home-furniture"]:
    c = gql(Q, {"h": h}).get("collectionByHandle") or {}
    mf = c.get("metafield")
    print("%-26s noindex metafield: %s" % (h, (mf or {}).get("value", "none")))
