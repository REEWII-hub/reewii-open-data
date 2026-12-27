# -*- coding: utf-8 -*-
"""Fix the 20-50 price rule (GREATER_THAN_OR_EQUAL_TO is not a valid enum) and push the widened fall family in the snippet."""
import http.client, io, json, ssl, time
ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]; THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def gql(q, v=None):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v or {}}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("GQLERR", json.dumps(d["errors"])[:300])
    return d.get("data") or {}


c = gql("""query{ collectionByHandle(handle:"fall-decor-20-50"){ id productsCount{count} } }""")["collectionByHandle"]
rules = [{"column": "TAG", "relation": "EQUALS", "condition": "season:shop-fall-decor"},
         {"column": "VARIANT_PRICE", "relation": "GREATER_THAN", "condition": "19.99"},
         {"column": "VARIANT_PRICE", "relation": "LESS_THAN", "condition": "50"}]
d = gql("""mutation($input: CollectionInput!){ collectionUpdate(input:$input){
  collection{ handle } userErrors{ field message } } }""",
        {"input": {"id": c["id"], "ruleSet": {"appliedDisjunctively": False, "rules": rules}}})
print("rule update:", (d.get("collectionUpdate") or {}).get("userErrors") or "OK")
time.sleep(6)
print("count now:", gql("""query{ collectionByHandle(handle:"fall-decor-20-50"){ productsCount{count} } }""")
      ["collectionByHandle"]["productsCount"]["count"])

snip = io.open(ROOT + r"\reewii-open-data\dist\rw-related-collections-snippet.liquid", encoding="utf-8").read()
old = 'assign family = "fall-decor,shop-fall-decor,fall-decor-under-20,fall-decor-20-50,fall-dried-plants,dried-flowers"'
new = 'assign family = "fall-decor,fall-decor-under-20,fall-decor-20-50,fall-living-room,fall-front-door,fall-flameless-candles,fall-throw-pillow-covers,fall-wreaths,fall-dried-plants,dried-flowers"'
assert old in snip
snip = snip.replace(old, new)
io.open(ROOT + r"\reewii-open-data\dist\rw-related-collections-snippet.liquid", "w", encoding="utf-8").write(snip)
C.request("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME),
          body=json.dumps({"asset": {"key": "snippets/rw-related-collections.liquid", "value": snip}}).encode(),
          headers=H)
r = C.getresponse(); r.read()
print("snippet:", r.status)
