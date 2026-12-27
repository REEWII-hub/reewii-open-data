# -*- coding: utf-8 -*-
"""审计集合 descriptionHtml 覆盖：空 / 短 / 已含内链。"""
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


cur, n, empty, short, withlink = None, 0, 0, 0, 0
samples = []
while True:
    after = ', after: "%s"' % cur if cur else ""
    d = gql('{ collections(first: 100%s) { pageInfo { hasNextPage endCursor } nodes { handle title '
            'descriptionHtml } } }' % after)
    c = d["collections"]
    for x in c["nodes"]:
        n += 1
        h = (x["descriptionHtml"] or "").strip()
        if len(h) < 20:
            empty += 1
            if len(samples) < 3:
                samples.append((x["handle"], h[:60]))
        elif len(h) < 400:
            short += 1
        if "<a " in h:
            withlink += 1
    if not c["pageInfo"]["hasNextPage"]:
        break
    cur = c["pageInfo"]["endCursor"]
print("collections:", n, "| description empty(<20 chars):", empty, "| short(<400):", short, "| has links:", withlink)
print("empty samples:", samples)
