# -*- coding: utf-8 -*-
"""扫描全站 1,008 集合的 answer_block/answer_note 现状，统计被引用的数据表，
为 batch 8（8 张未引用表）挑候选集合。只读。"""
import io, json, os, re, urllib.parse, urllib.request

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


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


Q = """query($c: String) { collections(first: 250, after: $c) {
  pageInfo { hasNextPage endCursor }
  nodes { handle title productsCount { count }
    blk: metafield(namespace: "custom", key: "answer_block") { value }
    nte: metafield(namespace: "custom", key: "answer_note") { value } } } }"""

nodes, cur = [], None
while True:
    d = gql(Q, {"c": cur})["collections"]
    nodes += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

withblk = [n for n in nodes if n["blk"]]
print("collections %d | with answer_block %d" % (len(nodes), len(withblk)))

tables = sorted({m.group(1) for n in withblk if n["nte"]
                 for m in [re.search(r"Open Data,\s*([a-z0-9\-]+\.csv)", n["nte"]["value"] or "")] if m})
print("cited tables (%d):" % len(tables))
for t in tables:
    print("  ", t)

json.dump({"scanned_at": "2026-12-20", "total": len(nodes),
           "with_block": [{"handle": n["handle"], "title": n["title"],
                           "products": n["productsCount"]["count"],
                           "chars": len(n["blk"]["value"] or ""),
                           "note": (n["nte"] or {}).get("value") if n["nte"] else None} for n in withblk],
           "cited_tables": tables},
          io.open(os.path.join(ROOT, "dist", "answer_block_state_2026-12-20.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

KEY = [("nightstand", ["nightstand"]), ("dresser", ["dresser"]), ("crib", ["crib", "nursery"]),
       ("laundry", ["laundry"]), ("doorway-stair", ["doorway", "stair", "hallway", "entry"]),
       ("closet-aisle", ["closet", "walk-in"]), ("coffee-table", ["coffee-table", "coffee table"]),
       ("clearance", ["clearance", "spacing", "walkway"])]
free = [n for n in nodes if not n["blk"]]
print("\nno-block collections: %d" % len(free))
for label, kws in KEY:
    hit = [n for n in free if any(k in (n["handle"] + " " + n["title"]).lower() for k in kws)]
    hit.sort(key=lambda n: -n["productsCount"]["count"])
    print("\n[%s] %d 候选" % (label, len(hit)))
    for n in hit[:8]:
        print("   %-52s %6d  %s" % (n["handle"][:52], n["productsCount"]["count"], n["title"][:40]))
