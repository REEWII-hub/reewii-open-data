# -*- coding: utf-8 -*-
"""列出无 answer_block 且商品数最多的集合，按商品数降序。输出 dist\_noblock_top.txt"""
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

Q = """query($c: String) { collections(first: 250, after: $c) {
  pageInfo { hasNextPage endCursor }
  nodes { handle title productsCount { count }
          blk: metafield(namespace: "custom", key: "answer_block") { value } } } }"""

rows, cur = [], None
while True:
    p = json.dumps({"query": Q, "variables": {"c": cur}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    d = r["data"]["collections"]
    for n in d["nodes"]:
        if not n["blk"]:
            rows.append((n["productsCount"]["count"], n["handle"], n["title"]))
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

rows.sort(reverse=True)
out = ["no-block collections: %d" % len(rows)]
for c, h, t in rows[:60]:
    out.append("%5d  %-44s %s" % (c, h, t))
io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\_noblock_top.txt",
        "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))
