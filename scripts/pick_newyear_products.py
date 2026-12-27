# -*- coding: utf-8 -*-
"""Pick real New Year party products: gold number balloons for 2027, confetti/latex
balloons, string lights, flameless candles, lanterns."""
import http.client, io, json, os, re, ssl, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
DIST = os.path.join(ROOT, "reewii-open-data", "dist")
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
TOK = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("GQL ERROR", json.dumps(d["errors"])[:300])
    return d


Q = """query($q:String!){ products(first:100, query:$q){ nodes{
  id handle title productType status
  priceRangeV2{ minVariantPrice{ amount } } } } }"""

pool = {}
for q in ['product_type:Balloons', 'title:*confetti*', 'title:*lantern*',
          'title:*string lights*', 'title:*flameless*']:
    for i in range(3):
        d = gql(Q, {"q": q})
        for n in ((d.get("data") or {}).get("products") or {}).get("nodes") or []:
            pool[n["handle"]] = n
    time.sleep(0.2)
print("pool size:", len(pool))

# number balloons for 2 0 2 7
want = []
for n in pool.values():
    t = n["title"]
    if re.search(r"Number|Foil|40 Inch|12 ?inch|Latex|Confetti|String Lights|Flameless|Lantern", t, re.I):
        want.append(n)

print("\n-- digits candidates (for 2027) --")
for n in sorted(want, key=lambda x: x["title"]):
    t = n["title"]
    if re.search(r"\b(2|0|7)\b", t) and re.search(r"foil|number", t, re.I):
        print("   %-8s %-7s %s" % (n["productType"][:8], n["priceRangeV2"]["minVariantPrice"]["amount"], t[:88]))

print("\n-- generic party decor candidates --")
for n in sorted(want, key=lambda x: x["title"]):
    t = n["title"]
    if re.search(r"Confetti|Latex|String Lights|Flameless|Lantern|Sticks", t, re.I):
        print("   %-16s %-7s %s" % (n["productType"][:16], n["priceRangeV2"]["minVariantPrice"]["amount"], t[:80]))

json.dump({h: {"id": n["id"], "title": n["title"], "type": n["productType"]}
           for h, n in pool.items()},
          io.open(os.path.join(DIST, "newyear-pool.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
