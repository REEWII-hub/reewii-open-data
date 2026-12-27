# -*- coding: utf-8 -*-
"""Do the style collections (rustic / modern / farmhouse / contemporary / industrial /
mid-century, each 48 items) actually hold different products, or the same 48 relabelled?"""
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


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    return json.loads(C.getresponse().read().decode())


Q = """query($h:String!){ collectionByHandle(handle:$h){
  title productsCount{count} products(first:50){ nodes{ id title } } } }"""

HANDLES = ["rustic-dining-room-furniture", "modern-dining-room-furniture",
           "industrial-dining-room-furniture", "farmhouse-dining-room-furniture",
           "contemporary-dining-room-furniture", "mid-century-modern-dining-room-furniture",
           "scandinavian-dining-room-furniture", "japandi-dining-room-furniture"]

sets = {}
for h in HANDLES:
    d = gql(Q, {"h": h})
    col = d["data"]["collectionByHandle"]
    if not col:
        print("%-42s NOT FOUND" % h); continue
    ids = {n["id"] for n in col["products"]["nodes"]}
    sets[h] = ids
    print("%-42s %4d items, distinct titles: %d" % (h, col["productsCount"]["count"], len(ids)))
    time.sleep(0.2)

base = "rustic-dining-room-furniture"
if base in sets:
    print("\noverlap against", base)
    for h, s in sets.items():
        if h == base:
            continue
        ov = len(s & sets[base]) / float(max(1, min(len(s), len(sets[base]))))
        print("  %-42s identical %.2f" % (h, ov))

# a couple of product titles, to see whether the 48 are even dining room pieces
d = gql(Q, {"h": base})
for n in d["data"]["collectionByHandle"]["products"]["nodes"][:8]:
    print("   sample:", n["title"][:88])
