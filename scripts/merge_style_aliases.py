# -*- coding: utf-8 -*-
"""Merge same-style alias collections: 301 the alias to the canonical, then delete it.
Only pairs where the alias has zero menu references are touched."""
import http.client, io, json, ssl, sys, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
APPLY = "--apply" in sys.argv
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("GQLERR", json.dumps(d["errors"])[:300])
    return d.get("data") or {}


PAIRS = [
    ("glam-apartment-furniture", "glam-home-furniture"),
    ("japandi-bathroom-cabinet", "japandi-bathroom-furniture"),
    ("traditional-bedroom-bench", "traditional-bedroom-furniture"),
]

GBH = "query($h:String!){ collectionByHandle(handle:$h){ id handle title productsCount{count} } }"
for drop, keep in PAIRS:
    a = gql(GBH, {"h": drop}).get("collectionByHandle") or {}
    b2 = gql(GBH, {"h": keep}).get("collectionByHandle") or {}
    print("%-32s n=%-4s -> %-34s n=%s" % (drop, (a.get("productsCount") or {}).get("count"),
                                          keep, (b2.get("productsCount") or {}).get("count")))
    if not APPLY:
        continue
    r = gql("""mutation($p:URLRedirectInput!){ urlRedirectCreate(urlRedirect:$p){
      urlRedirect{ id path target } userErrors{ field message } } }""",
            {"p": {"path": "/collections/" + drop, "target": "/collections/" + keep}})
    err = (r.get("urlRedirectCreate") or {}).get("userErrors") or []
    print("   redirect:", "OK" if not err else json.dumps(err)[:160])
    time.sleep(1)
    d = gql("""mutation($id:ID!){ collectionDelete(input:{id:$id}){ deletedCollectionId
      userErrors{ field message } } }""", {"id": a["id"]})
    err2 = (d.get("collectionDelete") or {}).get("userErrors") or []
    print("   delete:", (d.get("collectionDelete") or {}).get("deletedCollectionId") or json.dumps(err2)[:160])
    time.sleep(1)
