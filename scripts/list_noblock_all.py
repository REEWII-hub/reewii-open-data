# -*- coding: utf-8 -*-
"""把全部无 answer_block 的集合按商品数降序写到 dist\\_noblock_all.txt"""
import io, json, os, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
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


rows, cur, total, withblk = [], None, 0, 0
while True:
    after = ', after: "%s"' % cur if cur else ""
    d = gql('{ collections(first: 100%s) { pageInfo { hasNextPage endCursor } nodes { handle title '
            'productsCount { count } blk: metafield(namespace: "custom", key: "answer_block") { value } } } }' % after)
    c = d["collections"]
    for n in c["nodes"]:
        total += 1
        if n["blk"] and n["blk"]["value"]:
            withblk += 1
        else:
            rows.append((n["productsCount"]["count"], n["handle"], n["title"]))
    if not c["pageInfo"]["hasNextPage"]:
        break
    cur = c["pageInfo"]["endCursor"]

rows.sort(reverse=True)
out = ["collections %d | with answer_block %d | no-block %d" % (total, withblk, len(rows))]
out += ["%5d  %-46s %s" % r for r in rows]
io.open(os.path.join(ROOT, "dist", "_noblock_all.txt"), "w", encoding="utf-8").write("\n".join(out))
print(out[0])
print("rows written:", len(rows))
