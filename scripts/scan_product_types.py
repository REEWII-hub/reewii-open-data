# -*- coding: utf-8 -*-
"""Collect full productType distribution (read-only) -> dist/product-type-counts.json"""
import json, os, re, ssl, time, urllib.parse, urllib.request
from collections import Counter

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\product-type-counts.json"
P = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
OP = urllib.request.build_opener(urllib.request.ProxyHandler(P), urllib.request.HTTPSHandler(context=ctx))
e = dict(l.split("=", 1) for l in open(ENV, encoding="utf-8-sig").read().splitlines() if "=" in l)
SHOP = e["SHOPIFY_SHOP"].replace(".myshopify.com", ""); VER = e["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": e["SHOPIFY_CLIENT_ID"],
                            "client_secret": e["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(OP.open(urllib.request.Request("https://%s.myshopify.com/admin/oauth/access_token" % SHOP, data=b,
                                               headers={"Content-Type": "application/x-www-form-urlencoded"}), timeout=60).read())["access_token"]

Q = """query($c:String){ products(first:250, after:$c, sortKey:ID){ pageInfo{hasNextPage endCursor}
 edges{ node{ productType } } } }"""
cnt = Counter(); cur = None; n = 0; t0 = time.time()
while True:
    body = json.dumps({"query": Q, "variables": {"c": cur}}).encode()
    r = urllib.request.Request("https://%s.myshopify.com/admin/api/%s/graphql.json" % (SHOP, VER), data=body,
                               headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    d = None
    for i in range(5):
        try:
            d = json.loads(OP.open(r, timeout=90).read().decode())
            break
        except Exception as ex:
            print("  retry", i + 1, type(ex).__name__, flush=True); time.sleep(3 * (i + 1))
    blk = d["data"]["products"]
    for ed in blk["edges"]:
        cnt[ed["node"]["productType"] or ""] += 1
        n += 1
    if n % 5000 < 250:
        print("  %d %.0fs" % (n, time.time() - t0), flush=True)
    if not blk["pageInfo"]["hasNextPage"]:
        break
    cur = blk["pageInfo"]["endCursor"]; time.sleep(0.25)

CJK = re.compile(r"[\u4e00-\u9fff]")
cjk = {k: v for k, v in cnt.items() if CJK.search(k)}
all_types = dict(sorted(cnt.items(), key=lambda kv: -kv[1]))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump({"generated_at": time.strftime("%Y-%m-%d %H:%M:%S"), "products": n,
           "distinct": len(cnt), "cjk_distinct": len(cjk), "cjk_products": sum(cjk.values()),
           "cjk_types": dict(sorted(cjk.items(), key=lambda kv: -kv[1])),
           "all_types": all_types}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("products", n, "distinct", len(cnt), "cjk types", len(cjk), "cjk products", sum(cjk.values()), flush=True)
for k, v in sorted(cjk.items(), key=lambda kv: -kv[1])[:40]:
    print("   %-28s %d" % (k, v), flush=True)
print("saved", OUT)
