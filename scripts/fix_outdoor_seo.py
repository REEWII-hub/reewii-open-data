# -*- coding: utf-8 -*-
"""Set the missing SEO title for the outdoor collection and read it back."""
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


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H,
              body=json.dumps({"query": q, "variables": v}))
    return json.loads(C.getresponse().read().decode())


r = gql("""query{ collectionByHandle(handle:"outdoor"){ id title seo{title description} } }""", {})
c = r["data"]["collectionByHandle"]
title = "Outdoor Furniture & Patio Decor | ReeWii"
desc = c["seo"]["description"]
if not (desc or "").strip():
    desc = ("Shop outdoor furniture and patio decor at ReeWii, including carts, seating and "
            "seasonal pieces. Free US shipping and easy returns.")
print("current:", c["seo"], "| new title len", len(title), "| desc len", len(desc))

res = gql("""mutation($m:[MetafieldsSetInput!]!){
  metafieldsSet(metafields:$m){ metafields{key value} userErrors{field message} } }""",
          {"m": [
              {"ownerId": c["id"], "namespace": "global", "key": "title_tag",
               "type": "single_line_text_field", "value": title},
              {"ownerId": c["id"], "namespace": "global", "key": "description_tag",
               "type": "single_line_text_field", "value": desc},
          ]})
print("write:", json.dumps(res.get("data", {}))[:200])

r2 = gql("""query{ collectionByHandle(handle:"outdoor"){ seo{title description} } }""", {})
print("after:", r2["data"]["collectionByHandle"]["seo"])
