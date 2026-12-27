# -*- coding: utf-8 -*-
"""List the collections missing custom.faq_json."""
import http.client, io, json, ssl, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
HOST = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90); C.set_tunnel(HOST, 443)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
TOK = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}
PATH = "/admin/api/%s/graphql.json" % API


def gql(q, v):
    C.request("POST", PATH, body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    return json.loads(C.getresponse().read().decode())


Q = """query($c:String){ collections(first:100, after:$c, sortKey:ID){
  pageInfo{hasNextPage endCursor}
  nodes{ id handle title productsCount{count}
         metafield(namespace:"custom", key:"faq_json"){ value } } } }"""
cur, missing = None, []
while True:
    d = gql(Q, {"c": cur})
    conn = d["data"]["collections"]
    for n in conn["nodes"]:
        if not n["metafield"] or not (n["metafield"]["value"] or "").strip():
            missing.append((n["handle"], n["title"], n["productsCount"]["count"], n["id"]))
    if not conn["pageInfo"]["hasNextPage"]:
        break
    cur = conn["pageInfo"]["endCursor"]
    time.sleep(0.05)
print("missing faq_json:", len(missing))
for h, t, c, i in missing:
    print("  %-40s %-30s %5d items" % (h, t[:30], c))
json.dump([{"handle": h, "title": t, "count": c, "id": i} for h, t, c, i in missing],
          io.open(ROOT + r"\reewii-open-data\dist\collection-faq-missing.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
