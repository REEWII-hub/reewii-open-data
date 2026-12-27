# -*- coding: utf-8 -*-
"""从 Shopify 反查批量生成过的集合（用 VERIFY 句签名识别），落到 dist\\_bulk_handles.json。"""
import io, json, os, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
SIG = [
    "Measure the opening, the walkway and the wall it will sit against.",
    "Compare the listed size with the space you have already measured.",
    "Read the care and assembly notes before the box is opened.",
    "Check the weight against what the floor and the fixings will take.",
    "Look at the finish in daylight before you commit to a colour.",
    "Confirm the replacement parts are still available before you buy.",
    "Set the size against the room, not against the product photo.",
    "Ask what happens at the end of its life before it arrives.",
]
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


out, cur = [], None
while True:
    after = ', after: "%s"' % cur if cur else ""
    d = gql('{ collections(first: 100%s) { pageInfo { hasNextPage endCursor } nodes { handle title '
            'blk: metafield(namespace: "custom", key: "answer_block") { value } } } }' % after)
    c = d["collections"]
    for n in c["nodes"]:
        v = (n["blk"] or {}).get("value") or ""
        if any(s in v for s in SIG):
            out.append({"handle": n["handle"], "title": n["title"]})
    if not c["pageInfo"]["hasNextPage"]:
        break
    cur = c["pageInfo"]["endCursor"]

io.open(os.path.join(ROOT, "dist", "_bulk_handles.json"), "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))
print("recovered:", len(out))
