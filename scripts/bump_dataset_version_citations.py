# -*- coding: utf-8 -*-
"""全站数据集版本口径从 v2.2.0/24 tables/275 rows 升到 v2.4.0/25 tables/287 rows。
覆盖：所有集合的 custom.answer_note、所有页面的 body。用法 inspect | apply"""
import io, json, re, sys, urllib.parse, urllib.request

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


def gql(q, v=None):
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=json.dumps({"query": q, "variables": v or {}}).encode(),
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


MODE = sys.argv[1] if len(sys.argv) > 1 else "inspect"
SUBS = [("v2.2.0", "v2.4.0"), ("24 tables", "25 tables"), ("24 datasets", "25 datasets"),
        ("275 rows", "287 rows"), ("24 published tables", "25 published tables")]
# 变更日志是历史记录，不能整体替换，需单独追加 v2.4.0 条目
EXCLUDE = {"open-data-changelog"}


def fix(t):
    n = 0
    for a, c in SUBS:
        if a in t:
            n += t.count(a)
            t = t.replace(a, c)
    return t, n


# ---- 集合 answer_note ----
hits, todo, cursor, seen = 0, [], None, 0
while True:
    q = '{ collections(first: 250%s) { nodes { id handle metafield(namespace: "custom", key: "answer_note") { value } } pageInfo { hasNextPage endCursor } } }' % (
        ', after: "%s"' % cursor if cursor else "")
    d = gql(q)["collections"]
    for n in d["nodes"]:
        seen += 1
        v = ((n.get("metafield") or {}).get("value") or "")
        if not v:
            continue
        nv, k = fix(v)
        if k:
            hits += 1
            todo.append({"ownerId": n["id"], "namespace": "custom", "key": "answer_note",
                         "type": "multi_line_text_field", "value": nv})
    if not d["pageInfo"]["hasNextPage"]:
        break
    cursor = d["pageInfo"]["endCursor"]
print("collections scanned %d | notes needing bump %d" % (seen, hits))

# ---- 页面 body ----
phits, ptodo, cursor = 0, [], None
pseen = 0
while True:
    q = '{ pages(first: 100%s) { nodes { id handle body } pageInfo { hasNextPage endCursor } } }' % (
        ', after: "%s"' % cursor if cursor else "")
    d = gql(q)["pages"]
    for n in d["nodes"]:
        pseen += 1
        body = n["body"] or ""
        if n["handle"] in EXCLUDE:
            print("skip changelog %s (%d chars)" % (n["handle"], len(body)))
            continue
        if any(a in body for a, _ in SUBS):
            nb, k = fix(body)
            phits += 1
            ptodo.append({"id": n["id"], "handle": n["handle"], "body": nb, "n": k})
    if not d["pageInfo"]["hasNextPage"]:
        break
    cursor = d["pageInfo"]["endCursor"]
print("pages scanned %d | pages needing bump %d" % (pseen, phits))
for p in ptodo[:40]:
    print("   %-42s %d subs, %d chars" % (p["handle"], p["n"], len(p["body"])))

if MODE == "apply":
    for i in range(0, len(todo), 25):
        chunk = todo[i:i + 25]
        r = gql("""mutation($m: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""",
                {"m": chunk})
        print("notes chunk %d: userErrors %s" % (i // 25 + 1, r["metafieldsSet"]["userErrors"] or "ok"))
    for p in ptodo:
        r = gql("""mutation($id: ID!, $p: PageUpdateInput!) { pageUpdate(id: $id, page: $p) { page { handle } userErrors { field message } } }""",
                {"id": p["id"], "p": {"body": p["body"]}})
        print("page %-42s %s" % (p["handle"], r["pageUpdate"]["userErrors"] or "ok"))
