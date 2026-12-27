# -*- coding: utf-8 -*-
"""Verify the 14 written collection intros and try to set SEO for bedroom-furniture via metafields."""
import http.client, io, json, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = ROOT + r"\reewii-open-data\dist"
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


plan = json.loads(io.open(OUT + r"\thin_collection_copy_plan.json", encoding="utf-8").read())

# 1. read back descriptions
Q = """query($id:ID!){ collection(id:$id){ handle title descriptionHtml
  seo{title description} } }"""
ok = 0
for p in plan:
    r = gql(Q, {"id": p["id"]})
    c = (r.get("data") or {}).get("collection")
    dh = (c or {}).get("descriptionHtml") or ""
    if len(dh) > 400:
        ok += 1
        print("  ok %-24s %4d chars | %s" % (c["handle"], len(dh), dh[3:90]))
    else:
        print("  CHECK", p["handle"], json.dumps(r)[:160])
print("descriptions verified:", ok, "/", len(plan))

# 2. bedroom-furniture SEO via metafields (global.title_tag / description_tag)
r = gql("""query{ collectionByHandle(handle:"bedroom-furniture"){ id title productsCount{count}
  seo{title description} metafields(first:10, namespace:"global"){ nodes{key value type} } } }""", {})
c = r["data"]["collectionByHandle"]
print("\nbedroom-furniture:", c["id"], "| n =", c["productsCount"]["count"],
      "| seo:", c["seo"], "| mf:", c["metafields"]["nodes"])

title = "Bedroom Furniture | ReeWii"
desc = ("Shop bedroom furniture at ReeWii: beds, dressers, nightstands and storage in real "
        "dimensions, with free US shipping and easy returns.")
print("target title len", len(title), "desc len", len(desc))

MU = """mutation($m:[MetafieldsSetInput!]!){
  metafieldsSet(metafields:$m){ metafields{ key value } userErrors{field message} } }"""
res = gql(MU, {"m": [
    {"ownerId": c["id"], "namespace": "global", "key": "title_tag", "type": "single_line_text_field", "value": title},
    {"ownerId": c["id"], "namespace": "global", "key": "description_tag", "type": "single_line_text_field", "value": desc},
]})
print("metafieldsSet:", json.dumps(res)[:400])

r2 = gql("""query{ collectionByHandle(handle:"bedroom-furniture"){ seo{title description}
  metafields(first:10, namespace:"global"){ nodes{key value} } } }""", {})
print("after:", json.dumps(r2.get("data", {}))[:500])
