# -*- coding: utf-8 -*-
"""审计商品正文厚度与图片 alt 覆盖（前 400 个商品样本）。"""
import io, json, os, urllib.parse, urllib.request

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
os.environ["HTTPS_PROXY"] = os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


def gql(q):
    p = json.dumps({"query": q}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


cur, rows = None, []
for _ in range(4):
    after = ', after: "%s"' % cur if cur else ""
    d = gql('{ products(first: 100%s) { pageInfo { hasNextPage endCursor } nodes { handle '
            'descriptionHtml media(first: 10) { nodes { alt } } } } }' % after)["products"]
    rows += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

n = len(rows)
thin = [r for r in rows if len(r["descriptionHtml"] or "") < 400]
empty = [r for r in rows if len(r["descriptionHtml"] or "") < 50]
noalt = 0
img_tot = 0
all_alt_missing = 0
for r in rows:
    alts = [m["alt"] or "" for m in r["media"]["nodes"]]
    img_tot += len(alts)
    miss = sum(1 for a in alts if not a.strip())
    noalt += miss
    if alts and miss == len(alts):
        all_alt_missing += 1
print("products sampled:", n)
print("desc <400 chars:", len(thin), "| desc <50:", len(empty))
print("images checked:", img_tot, "| missing alt:", noalt, "| products with zero alt:", all_alt_missing)
json.dump([{"h": r["handle"], "d": len(r["descriptionHtml"] or ""),
            "a": sum(1 for m in r["media"]["nodes"] if not (m["alt"] or "").strip()),
            "t": len(r["media"]["nodes"])} for r in rows],
          io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\_prod_sample_quality.json", "w",
                  encoding="utf-8"), ensure_ascii=False)
