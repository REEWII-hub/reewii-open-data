# -*- coding: utf-8 -*-
"""API-side verification: metafield values, snippet version, theme hook, redirect list."""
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


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("GQLERR", json.dumps(d["errors"])[:200])
    return d.get("data") or {}


Q = """query($h:String!){ collectionByHandle(handle:$h){ handle productsCount{count}
  related: metafield(namespace:"custom", key:"rw_related"){ value } } }"""
for h in ["nightstands", "coffee-tables", "fall-decor", "boho-nightstands",
          "japandi-home-furniture", "kitchen-knives"]:
    c = gql(Q, {"h": h}).get("collectionByHandle") or {}
    print("%-26s n=%-5s -> %s" % (h, (c.get("productsCount") or {}).get("count"),
                                  (c.get("related") or {}).get("value", "MISSING")))

# snippet version
C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=snippets/rw-related-collections.liquid"
          % (API, THEME), headers=H)
v = json.loads(C.getresponse().read().decode())["asset"]["value"]
print("\nsnippet bytes:", len(v),
      "| uses metafield:", "metafields.custom.rw_related" in v,
      "| self-link guard:", "handle != h" in v)

# theme hook
C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=layout/theme.liquid" % (API, THEME), headers=H)
t = json.loads(C.getresponse().read().decode())["asset"]["value"]
print("theme hook:", "rw-noindex-thin-collection" in t,
      "| related render:", "rw-related-collections" in t)

# redirects still in place
C.request("GET", "/admin/api/%s/redirects.json?limit=250" % API, headers=H)
reds = json.loads(C.getresponse().read().decode())["redirects"]
want = ["glam-apartment-furniture", "japandi-bathroom-cabinet", "traditional-bedroom-bench",
        "japandi", "boho-furniture", "contemporary", "mid-century-modern",
        "shop-fall-decor"]
have = {r["path"]: r["target"] for r in reds}
print("\n301 check:")
for w in want:
    print("  %-34s -> %s" % ("/collections/" + w, have.get("/collections/" + w, "MISSING")))
