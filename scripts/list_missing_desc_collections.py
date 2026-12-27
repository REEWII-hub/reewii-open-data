# -*- coding: utf-8 -*-
"""List the 131 collections with empty/short descriptions and sample their products."""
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


Q = """query($c:String){
  collections(first:250, after:$c){
    pageInfo{hasNextPage endCursor}
    nodes{ id handle title descriptionHtml seo{title description} productsCount{count}
      products(first:6){ nodes{ title productType } } } } }"""
cur = None
cols = []
for _ in range(6):
    r = gql(Q, {"c": cur})
    if "errors" in r:
        print("ERR", json.dumps(r["errors"])[:300]); break
    d = r["data"]["collections"]
    cols += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

bad = [c for c in cols if len((c["descriptionHtml"] or "").strip()) < 40]
print("count:", len(bad), "| total:", len(cols))
for c in bad:
    types = ",".join(sorted({(p["productType"] or "-") for p in c["products"]["nodes"]}))[:60]
    print("%-42s %-38s n=%-4s types=%s" % (c["handle"][:42], c["title"][:38], c["productsCount"]["count"], types))

io.open(ROOT + r"\reewii-open-data\dist\collections_missing_desc.json", "w", encoding="utf-8").write(
    json.dumps([{"id": c["id"], "handle": c["handle"], "title": c["title"],
                 "n": c["productsCount"]["count"], "seo": c["seo"],
                 "samples": [p["title"] for p in c["products"]["nodes"]]} for c in bad],
               ensure_ascii=False, indent=1))
