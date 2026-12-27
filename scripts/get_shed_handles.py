# -*- coding: utf-8 -*-
"""Get exact handle + collections for a multi-variant product (to verify card discount behaviour)."""
import http.client, io, json, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}

Q = """query{ products(first:3, query:"handle:8ft-x-4ft-outdoor-metal-storage-shed*"){ nodes{
  handle title onlineStoreUrl status
  collections(first:10){ nodes{ handle title } }
  variants(first:5){ nodes{ title price compareAtPrice } } } } }"""
C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H, body=json.dumps({"query": Q}))
r = json.loads(C.getresponse().read().decode())
for p in r["data"]["products"]["nodes"]:
    print("handle:", p["handle"], "|", p["status"])
    print("url:", p["onlineStoreUrl"])
    print("cols:", [c["handle"] for c in p["collections"]["nodes"]])
    for v in p["variants"]["nodes"]:
        print("   ", v["title"], v["price"], v["compareAtPrice"])
