# -*- coding: utf-8 -*-
"""Fetch every collection handle via GraphQL cursor pagination."""
import io, json, ssl, http.client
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


def gql(q, v=None):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v or {}}).encode(), headers=H)
    r = C.getresponse(); raw = r.read().decode()
    d = json.loads(raw)
    if "errors" in d:
        print("GQLERR", json.dumps(d["errors"])[:400])
    return d.get("data")


Q = """query($after:String){ collections(first:250, after:$after, sortKey:UPDATED_AT){
  pageInfo{hasNextPage endCursor} edges{ node{ handle title productsCount{count} } } } }"""
rows, after = [], None
while True:
    d = gql(Q, {"after": after})
    if not d: break
    cc = d["collections"]
    for e in cc["edges"]:
        n = e["node"]; rows.append({"handle": n["handle"], "title": n["title"], "n": n["productsCount"]["count"]})
    if not cc["pageInfo"]["hasNextPage"]: break
    after = cc["pageInfo"]["endCursor"]

print("collections:", len(rows))
io.open(ROOT + r"\reewii-open-data\dist\all-handles.json", "w", encoding="utf-8").write(
    json.dumps(rows, ensure_ascii=False, indent=1))
hs = sorted(r["handle"] for r in rows)
for w in ["boho", "japandi", "glam", "traditional", "modern", "farmhouse", "scandinavian", "rustic", "industrial", "minimalist", "contemporary", "mid-century", "french-country", "shabby-chic"]:
    sub = [h for h in hs if h.startswith(w + "-")]
    print("\n[%s] %d -> %s" % (w, len(sub), ", ".join(sub)))
