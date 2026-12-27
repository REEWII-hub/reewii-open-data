# -*- coding: utf-8 -*-
"""Inventory: all collections -> handle, title, product count, has answer_block. Writes CSV."""
import io, json, urllib.parse, urllib.request, csv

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
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:500])
    return r["data"]

Q = """
query($after: String) {
  collections(first: 250, after: $after) {
    pageInfo { hasNextPage endCursor }
    nodes {
      handle title
      productsCount { count }
      answer: metafield(namespace: "custom", key: "answer_block") { value }
    }
  }
}"""
rows, after = [], None
while True:
    d = gql(Q, {"after": after})["collections"]
    for n in d["nodes"]:
        ab = n["answer"] and n["answer"]["value"]
        rows.append([n["handle"], n["title"], n["productsCount"]["count"], "yes" if ab else "no",
                     len(ab or "")])
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]

out = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\reewii-collection-answerblock-inventory.csv"
with io.open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["handle", "title", "products", "has_answer_block", "answer_block_chars"])
    w.writerows(sorted(rows, key=lambda r: -r[2]))
have = sum(1 for r in rows if r[3] == "yes")
print("collections:", len(rows), "with_answer_block:", have, "->", out)
print("top 15 by products without block:")
for r in sorted([r for r in rows if r[3] == "no"], key=lambda r: -r[2])[:15]:
    print("  %5d  %s  (%s)" % (r[2], r[0], r[1][:44]))
