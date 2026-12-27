# -*- coding: utf-8 -*-
"""Sample existing collection descriptions to match voice before writing new ones."""
import http.client, io, json, ssl, re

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
  collections(first:60, after:$c){
    pageInfo{hasNextPage endCursor}
    nodes{ handle title descriptionHtml seo{title description} productsCount{count} } } }"""
d = gql(Q, {"c": None})["data"]["collections"]
good = [c for c in d["nodes"] if len((c["descriptionHtml"] or "")) > 300][:6]
for c in good:
    print("=" * 90)
    print(c["handle"], "|", c["title"], "| n=", c["productsCount"]["count"])
    print("SEO:", c["seo"]["title"], "||", c["seo"]["description"])
    txt = re.sub(r"<[^>]+>", " ", c["descriptionHtml"] or "")
    print(re.sub(r"\s+", " ", txt).strip()[:900])
