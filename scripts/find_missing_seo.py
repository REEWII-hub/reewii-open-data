# -*- coding: utf-8 -*-
"""Find the single collection that still has no SEO title/description."""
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


Q = """query($c:String){ collections(first:250, after:$c){
  pageInfo{hasNextPage endCursor}
  nodes{ id handle title seo{title description} productsCount{count} } } }"""
cur = None
miss = []
while True:
    r = gql(Q, {"c": cur})
    d = r["data"]["collections"]
    for n in d["nodes"]:
        if not (n["seo"]["title"] or "").strip() or not (n["seo"]["description"] or "").strip():
            miss.append(n)
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

print("missing seo:", len(miss))
for n in miss:
    print(" ", n["handle"], "|", n["title"], "| n =", n["productsCount"]["count"], "|", n["seo"])
io.open(ROOT + r"\reewii-open-data\dist\collections_missing_seo.json", "w", encoding="utf-8").write(
    json.dumps(miss, ensure_ascii=False, indent=1))
