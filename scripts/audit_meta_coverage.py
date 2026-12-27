# -*- coding: utf-8 -*-
"""Nightly SEO audit: collection + product metadata coverage (read-only)."""
import http.client, io, json, ssl, collections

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


CQ = """query($c:String){
  collections(first:250, after:$c){
    pageInfo{hasNextPage endCursor}
    nodes{ handle title
      descriptionHtml
      seo{ title description }
      productsCount{count}
      ruleSet{ rules{column relation condition} }
      image{ url }
    } } }"""

cur = None
cols = []
for _ in range(10):
    r = gql(CQ, {"c": cur})
    if "errors" in r:
        print("ERR", json.dumps(r["errors"])[:300]); break
    d = r["data"]["collections"]
    cols += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

print("collections:", len(cols))
no_desc = [c for c in cols if not (c["descriptionHtml"] or "").strip() or len((c["descriptionHtml"] or "").strip()) < 40]
no_seo_t = [c for c in cols if not (c["seo"]["title"] or "").strip()]
no_seo_d = [c for c in cols if not (c["seo"]["description"] or "").strip()]
zero = [c for c in cols if c["productsCount"]["count"] == 0]
print("  empty/short description:", len(no_desc))
print("  missing seo.title:", len(no_seo_t))
print("  missing seo.description:", len(no_seo_d))
print("  zero products:", len(zero))

# how many no-desc collections actually have products (worth writing)
nd_with_products = [c for c in no_desc if c["productsCount"]["count"] > 0]
print("  empty desc WITH products:", len(nd_with_products))
print("  samples:", [(c["handle"][:40], c["productsCount"]["count"]) for c in nd_with_products[:6]])

PQ = """query($c:String){
  products(first:250, after:$c, query:"status:active"){
    pageInfo{hasNextPage endCursor}
    nodes{ handle title
      media(first:10){ nodes{ alt } }
      seo{ title description } } } }"""

cur = None
n = 0
img_missing_alt = 0
img_total = 0
p_no_seo_d = 0
p_no_seo_t = 0
p_title_long = 0
for _ in range(40):
    r = gql(PQ, {"c": cur})
    if "errors" in r:
        print("ERR", json.dumps(r["errors"])[:300]); break
    d = r["data"]["products"]
    for p in d["nodes"]:
        n += 1
        alts = [m.get("alt") or "" for m in p["media"]["nodes"]]
        img_total += len(alts)
        img_missing_alt += sum(1 for a in alts if not a.strip())
        if not (p["seo"]["description"] or "").strip():
            p_no_seo_d += 1
        if not (p["seo"]["title"] or "").strip():
            p_no_seo_t += 1
        t = (p["seo"]["title"] or p["title"] or "")
        if len(t) > 60:
            p_title_long += 1
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

print("\nproducts scanned:", n)
print("  media items:", img_total, "| missing alt:", img_missing_alt)
print("  missing seo.description:", p_no_seo_d)
print("  missing seo.title:", p_no_seo_t)
print("  title > 60 chars:", p_title_long)
