# -*- coding: utf-8 -*-
"""Find products where SOME variants are discounted but the card cannot show it.

Liquid: product.compare_at_price == compare_at_price_min (lowest variant compare-at).
If the cheapest variant has no compare-at, the min is null/0 -> `compare_at_price > price`
is false -> collection card renders a bare price, while the PDP (selected variant)
may still show a strike + % off.
"""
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

Q = """query($cursor:String){
  products(first:250, after:$cursor, query:"status:active") {
    pageInfo{hasNextPage endCursor}
    nodes{ handle
      variants(first:100){ nodes{ price compareAtPrice } } } } }"""

cursor = None
n = 0
single = 0
multi = 0
mixed = []          # some discounted, some not -> card loses discount
all_none = 0
uniform = 0
for _ in range(40):
    QV = {"query": Q, "variables": {"cursor": cursor}}
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H, body=json.dumps(QV))
    r = json.loads(C.getresponse().read().decode())
    if "errors" in r:
        print("ERR", json.dumps(r["errors"])[:300]); break
    d = r["data"]["products"]
    for p in d["nodes"]:
        n += 1
        vs = p["variants"]["nodes"]
        if len(vs) < 2:
            single += 1
            continue
        multi += 1
        disc = [v for v in vs if v["compareAtPrice"] and float(v["compareAtPrice"]) > float(v["price"])]
        if not disc:
            all_none += 1
        elif len(disc) == len(vs):
            uniform += 1
        else:
            mixed.append((p["handle"], len(vs), len(disc)))
    if not d["pageInfo"]["hasNextPage"]:
        break
    cursor = d["pageInfo"]["endCursor"]

print("active products scanned:", n)
print("single-variant:", single, "| multi-variant:", multi)
print("  multi all discounted:", uniform, "| multi none discounted:", all_none)
print("  MIXED (some discounted, cheapest not) -> card drops the discount:", len(mixed))
for h, a, b2 in mixed[:15]:
    print("   -", h[:70], "variants=%d discounted=%d" % (a, b2))
