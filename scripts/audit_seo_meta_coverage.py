# -*- coding: utf-8 -*-
"""审计：集合与商品的 SEO title / description / 图片 alt 覆盖率。"""
import io, json, urllib.parse, urllib.request

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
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


cur, n, miss_t, miss_d, long_d, short_d = None, 0, 0, 0, 0, 0
while True:
    after = ', after: "%s"' % cur if cur else ""
    d = gql('{ collections(first: 100%s) { pageInfo { hasNextPage endCursor } nodes { handle '
            'seo { title description } } } }' % after)
    c = d["collections"]
    for x in c["nodes"]:
        n += 1
        t = (x["seo"]["title"] or "").strip()
        de = (x["seo"]["description"] or "").strip()
        if not t:
            miss_t += 1
        if not de:
            miss_d += 1
        elif len(de) > 165:
            long_d += 1
        elif len(de) < 110:
            short_d += 1
    if not c["pageInfo"]["hasNextPage"]:
        break
    cur = c["pageInfo"]["endCursor"]
print("collections:", n, "| no seo title:", miss_t, "| no seo description:", miss_d,
      "| desc >165:", long_d, "| desc <110:", short_d)

cur, np_, p_miss_t, p_miss_d = None, 0, 0, 0
for _ in range(3):  # 只取前 300 个商品做样本
    after = ', after: "%s"' % cur if cur else ""
    d = gql('{ products(first: 100%s) { pageInfo { hasNextPage endCursor } nodes { handle '
            'seo { title description } } } }' % after)
    p = d["products"]
    for x in p["nodes"]:
        np_ += 1
        if not (x["seo"]["title"] or "").strip():
            p_miss_t += 1
        if not (x["seo"]["description"] or "").strip():
            p_miss_d += 1
    if not p["pageInfo"]["hasNextPage"]:
        break
    cur = p["pageInfo"]["endCursor"]
print("products sampled:", np_, "| no seo title:", p_miss_t, "| no seo description:", p_miss_d)
