# -*- coding: utf-8 -*-
"""Inspect live collection templates: which handles use which suffix, and does the
collection-description section survive in their template order."""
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


def conn():
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=180)
    C.set_tunnel(SHOP, 443)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    return C, json.loads(C.getresponse().read().decode())["access_token"]


C, tok = conn()
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def asset(key):
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
    r = C.getresponse(); d = json.loads(r.read().decode())
    return d["asset"]["value"]


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    return json.loads(C.getresponse().read().decode())


for h in ["fall-decor", "fall-decor-under-20", "fall-decor-20-50", "boho-bedroom-furniture"]:
    d = gql("""query($h:String!){ collectionByHandle(handle:$h){ title templateSuffix
      descriptionHtml } }""", {"h": h})
    c = (d.get("data") or {}).get("collectionByHandle") or {}
    print("%-24s suffix=%-22s desc=%d chars" % (h, c.get("templateSuffix"), len(c.get("descriptionHtml") or "")))

T = json.loads(asset("templates/collection.json"))
print("\ncollection.json order:", T["order"])
print("has description section:", any(v.get("type") == "collection-description" for v in T["sections"].values()))

for key in ["templates/collection.fall-decor.json"]:
    try:
        J = json.loads(asset(key))
        print("\n%s order: %s" % (key, J["order"]))
        print("  types:", [v.get("type") for v in J["sections"].values()])
    except Exception as e:
        print(key, "ERR", e)
