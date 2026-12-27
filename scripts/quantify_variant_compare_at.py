# -*- coding: utf-8 -*-
"""Quantify multi-variant products whose variant compare-at prices differ
=> Liquid's product.compare_at_price is null for them, so cards lose the discount."""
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
  products(first:100, after:$cursor, query:"status:active") {
    pageInfo{hasNextPage endCursor}
    nodes{ handle
      variants(first:50){ nodes{ price compareAtPrice } } } } }"""

cursor = None
stats = {"total": 0, "multi": 0, "ca_differs": 0, "ca_same": 0, "ca_none": 0}
examples = []
for _ in range(3):
    QV = {"query": Q, "variables": {"cursor": cursor}}
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H, body=json.dumps(QV))
    r = json.loads(C.getresponse().read().decode())
    if "errors" in r:
        print("ERR", json.dumps(r["errors"])[:300]); break
    d = r["data"]["products"]
    for p in d["nodes"]:
        stats["total"] += 1
        vs = p["variants"]["nodes"]
        if len(vs) < 2: continue
        stats["multi"] += 1
        cas = set(v["compareAtPrice"] for v in vs)
        if len(cas) == 1:
            if list(cas)[0] is None: stats["ca_none"] += 1
            else: stats["ca_same"] += 1
        else:
            stats["ca_differs"] += 1
            if len(examples) < 8:
                examples.append((p["handle"][:50], sorted(x or "-" for x in cas)[:4],
                                 sorted(set(v["price"] for v in vs))[:3]))
    if not d["pageInfo"]["hasNextPage"]: break
    cursor = d["pageInfo"]["endCursor"]

print(stats)
print("\n多规格且各规格划线价不同（卡片拿不到 compare_at）示例:")
for h, cas, ps in examples:
    print("  %-52s CA=%s price=%s" % (h, cas, ps))
