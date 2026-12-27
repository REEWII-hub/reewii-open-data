# -*- coding: utf-8 -*-
"""Pull the real product mix of the empty big collections so the copy can be
grounded in what is actually there (not invented)."""
import http.client, io, json, os, ssl, time, collections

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


Q = """query($h:String!){
  collectionByHandle(handle:$h){
    title productsCount{ count }
    products(first:40, sortKey:BEST_SELLING){
      nodes{ title productType vendor }
    }
  }
}"""

HANDLES = ["bath", "cookware", "holiday-gifts", "seasonal-decor",
           "kitchen-dining", "appliances", "automotive-lighting"]

out = {}
for h in HANDLES:
    d = gql(Q, {"h": h})
    col = d["data"]["collectionByHandle"]
    if not col:
        print(h, "NOT FOUND"); continue
    types = collections.Counter(p["productType"] for p in col["products"]["nodes"])
    vendors = collections.Counter(p["vendor"] for p in col["products"]["nodes"])
    out[h] = {
        "title": col["title"], "count": col["productsCount"]["count"],
        "types": types.most_common(12),
        "titles": [p["title"] for p in col["products"]["nodes"][:14]],
    }
    print("\n== %s (%s) %d 件" % (h, col["title"], col["productsCount"]["count"]))
    print("   类型:", ", ".join("%s×%d" % t for t in types.most_common(8)))
    for t in out[h]["titles"][:6]:
        print("   -", t[:96])
    time.sleep(0.2)

json.dump(out, io.open(os.path.join(ROOT, "reewii-open-data", "dist", "big-collection-samples.json"),
                       "w", encoding="utf-8"), ensure_ascii=False, indent=1)
