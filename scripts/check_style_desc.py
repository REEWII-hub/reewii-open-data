# -*- coding: utf-8 -*-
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
body = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
        % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=body,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}

Q = ("query($h:String!){collectionByHandle(handle:$h){title templateSuffix "
     "descriptionHtml productsCount{count}}}")
for h in ["boho-furniture", "rustic", "traditional", "christmas", "new-year-2027",
          "boho-living", "boho-bedroom"]:
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": Q, "variables": {"h": h}}).encode(), headers=H)
    c = (json.loads(C.getresponse().read().decode())["data"]["collectionByHandle"]) or {}
    print("%-18s suffix=%-18s n=%-4s desc=%d" % (
        h, c.get("templateSuffix"), (c.get("productsCount") or {}).get("count"),
        len(c.get("descriptionHtml") or "")))
