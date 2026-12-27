# -*- coding: utf-8 -*-
"""Verify: rescan catalog, count productType values containing CJK chars."""
import http.client, io, json, os, re, ssl, time, collections

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
ENV = os.path.join(ROOT, "reewii-seo", ".env")
OUT = os.path.join(ROOT, "reewii-open-data", "dist", "type-verify.json")

env = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "")
HOST = SHOP + ".myshopify.com"
PATH = "/admin/api/%s/graphql.json" % env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
CJK = re.compile(r"[\u4e00-\u9fff]")


def conn():
    c = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=60)
    c.set_tunnel(HOST, 443)
    return c


c = conn()
body = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
        % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
c.request("POST", "/admin/oauth/access_token", body=body,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(c.getresponse().read().decode())["access_token"]
print("token ok", flush=True)

Q = """query($c:String){ products(first:100, after:$c, sortKey:ID){ pageInfo{hasNextPage endCursor}
 edges{ node{ id productType } } } }"""


def gql(q, v):
    c.request("POST", PATH, body=json.dumps({"query": q, "variables": v}).encode(),
              headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
    return json.loads(c.getresponse().read().decode())


seen = 0
cur = None
bad = collections.Counter()
types = collections.Counter()
t0 = time.time()
while True:
    d = gql(Q, {"c": cur})
    blk = d["data"]["products"]
    for ed in blk["edges"]:
        n = ed["node"]; seen += 1
        pt = n["productType"] or ""
        types[pt] += 1
        if CJK.search(pt):
            bad[pt] += 1
    if seen % 5000 < 100:
        print("%s scanned %d cjk_products %d" % (time.strftime("%H:%M:%S"), seen, sum(bad.values())), flush=True)
    if not blk["pageInfo"]["hasNextPage"]:
        break
    cur = blk["pageInfo"]["endCursor"]

res = {"scanned": seen, "cjk_products": sum(bad.values()), "cjk_types": len(bad),
       "total_types": len(types), "cjk_detail": bad.most_common(),
       "top_types": types.most_common(15), "seconds": round(time.time() - t0)}
json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "cjk_detail"}, ensure_ascii=False), flush=True)
print("cjk types left:", res["cjk_types"], "products:", res["cjk_products"], flush=True)
