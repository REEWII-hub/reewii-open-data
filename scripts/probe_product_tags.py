# -*- coding: utf-8 -*-
"""Dump tags + price-related metafields of the coffee-table product; look for a hardcoded 139.19."""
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

Q = """query($q:String!){ products(first:1, query:$q){ nodes{
  handle title tags createdAt updatedAt
  metafields(first:25){ nodes{ namespace key value type } } } } }"""
C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H,
          body=json.dumps({"query": Q, "variables": {"q": "handle:3-pieces-coffee-table-set-for-living-room-2-tier-round-rattan-coffee-end-side-table-boho-living-room-table-set-office"}}))
r = json.loads(C.getresponse().read().decode())
p = r["data"]["products"]["nodes"][0]
print("updatedAt:", p["updatedAt"], "createdAt:", p["createdAt"])
print("tags:", ", ".join(p["tags"]))
for m in p["metafields"]["nodes"]:
    print("  mf %s.%s = %s" % (m["namespace"], m["key"], str(m["value"])[:120]))
