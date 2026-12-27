# -*- coding: utf-8 -*-
"""How many collections actually carry custom.answer_block, and which."""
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


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


q = """
{ collections(first: 8, query: "handle:sofas") {
    nodes { handle title
      metafield(namespace: "custom", key: "answer_block") { value }
      metafieldNote: metafield(namespace: "custom", key: "answer_note") { value } } } }
"""
d = gql(q)
for n in d["collections"]["nodes"]:
    print(n["handle"], "| answer_block:", bool(n["metafield"]), "| note:", bool(n["metafieldNote"]))

# theme snippet presence
q2 = '{ theme(id: "%s") { files(first: 250, filenames: ["snippets/rw-answer-block.liquid"]) { nodes { filename size } } } }' % env["SHOPIFY_THEME_ID"]
try:
    print(gql(q2))
except Exception as e:
    print("theme query failed:", str(e)[:200])
