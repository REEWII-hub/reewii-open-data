# -*- coding: utf-8 -*-
"""按 GA4 AI 落地流量给无答案块集合排序（一次拉全量集合）。"""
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
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=json.dumps({"query": q}).encode(),
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


rows, cur = {}, None
while True:
    after = ', after: "%s"' % cur if cur else ""
    d = gql('{ collections(first: 250%s) { pageInfo { hasNextPage endCursor } nodes { handle '
            'productsCount { count } metafield(namespace:"custom", key:"answer_block") { value } } } }' % after)["collections"]
    for n in d["nodes"]:
        rows[n["handle"]] = (n["productsCount"]["count"], bool(n["metafield"] and n["metafield"]["value"].strip()))
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

score = json.load(io.open(os.path.join(ROOT, "dist", "collection_ai_score.json"), encoding="utf-8"))["score"]
cand = [(v, h, rows.get(h, (0, False))[0]) for h, v in score.items()
        if h in rows and not rows[h][1]]
cand.sort(key=lambda x: -x[0])
print("no-block scored:", len(cand), "| total no-block:", sum(1 for h in rows if not rows[h][1]))
for v, h, c in cand[:120]:
    print("%5d  %-44s products %5d" % (v, h[:44], c))
