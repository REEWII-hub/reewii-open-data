# -*- coding: utf-8 -*-
"""Authoritative recount: how many collections still have no usable description."""
import http.client, io, json, re, ssl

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


Q = """query($c:String){
  collections(first:250, after:$c){
    pageInfo{hasNextPage endCursor}
    nodes{ handle title descriptionHtml productsCount{count} seo{title description} } } }"""

cur, total, thin, no_seo = None, 0, [], 0
while True:
    r = gql(Q, {"c": cur})
    d = r["data"]["collections"]
    for n in d["nodes"]:
        total += 1
        txt = re.sub(r"<[^>]+>", "", n["descriptionHtml"] or "").strip()
        if len(txt) < 60:
            thin.append((n["handle"], n["title"], n["productsCount"]["count"], len(txt)))
        if not (n["seo"]["title"] or "").strip() or not (n["seo"]["description"] or "").strip():
            no_seo += 1
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

print("collections total:", total)
print("still without usable description:", len(thin))
print("missing seo title/description:", no_seo)
for h, t, n, ln in sorted(thin, key=lambda x: -x[2]):
    print("  %-40s %-32s n=%-5d desc=%d" % (h, t[:32], n, ln))
io.open(OUT + r"\collections_still_thin.json", "w", encoding="utf-8").write(
    json.dumps([{"handle": h, "title": t, "n": n, "desc_len": ln} for h, t, n, ln in thin],
               ensure_ascii=False, indent=1))
