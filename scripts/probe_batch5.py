# -*- coding: utf-8 -*-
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
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=json.dumps({"query": q}).encode(),
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


# 1) 全量集合清点，核对答案块总数
total = 0
withblock = 0
cursor = None
while True:
    after = ', after: "%s"' % cursor if cursor else ""
    q = ('{ collections(first: 250%s) { pageInfo { hasNextPage endCursor } nodes { handle '
         'productsCount { count } metafield(namespace:"custom", key:"answer_block") { value } } } }' % after)
    d = gql(q)["collections"]
    for n in d["nodes"]:
        total += 1
        if n["metafield"] and n["metafield"]["value"].strip():
            withblock += 1
    if not d["pageInfo"]["hasNextPage"]:
        break
    cursor = d["pageInfo"]["endCursor"]
print("collections total=%d  with_answer_block=%d" % (total, withblock))

# 2) closet / 过道 / 走道 相关集合，给 closet-aisle 表找落点
for kw in ["closet", "wardrobe", "storage", "hallway", "entryway", "aisle", "pantry", "mudroom"]:
    q = ('{ collections(first: 10, query: "title:*%s*") { nodes { handle title productsCount { count } '
         'metafield(namespace:"custom", key:"answer_block") { value } } } }' % kw)
    nodes = gql(q)["collections"]["nodes"]
    print("==", kw, len(nodes))
    for n in sorted(nodes, key=lambda x: -x["productsCount"]["count"]):
        print("   %-34s %-6d block=%s  %s" % (n["handle"], n["productsCount"]["count"],
                                             "YES" if n["metafield"] else "-", n["title"][:44]))
