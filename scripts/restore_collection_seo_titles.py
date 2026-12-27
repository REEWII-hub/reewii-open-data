# -*- coding: utf-8 -*-
"""回补被 collectionUpdate 清空的 seo.title（来源：dist\\_collections_dump.json 原始快照）。"""
import io, json, os, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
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


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


dump = {c["handle"]: c for c in json.load(io.open(os.path.join(ROOT, "dist", "_collections_dump.json"), encoding="utf-8"))}
rows, cur = [], None
while True:
    after = ', after: "%s"' % cur if cur else ""
    c = gql('{ collections(first: 100%s) { pageInfo { hasNextPage endCursor } nodes { id handle '
            'seo { title description } } } }' % after)["collections"]
    rows += c["nodes"]
    if not c["pageInfo"]["hasNextPage"]:
        break
    cur = c["pageInfo"]["endCursor"]

MUT = '''mutation u($input: CollectionInput!) { collectionUpdate(input: $input) {
  collection { handle seo { title description } } userErrors { field message } } }'''
ok, bad, skipped = 0, [], 0
for x in rows:
    if (x["seo"]["title"] or "").strip():
        continue
    d = dump.get(x["handle"])
    if not d or not d["seo_title"]:
        skipped += 1
        continue
    r = gql(MUT, {"input": {"id": x["id"], "seo": {"title": d["seo_title"],
                                                   "description": x["seo"]["description"] or d["seo_desc"]}}})["collectionUpdate"]
    if r["userErrors"]:
        bad.append((x["handle"], r["userErrors"]))
    else:
        ok += 1
print("restored:", ok, "| skipped(no snapshot title):", skipped, "| failed:", len(bad))
for y in bad[:5]:
    print("  FAIL", y)
