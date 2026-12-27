# -*- coding: utf-8 -*-
"""Pre-flight v2: resolve candidate handles to collection ids, then look for those ids in every menu."""
import io, json, urllib.request, urllib.parse

env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
body = urllib.parse.urlencode({"grant_type": "client_credentials",
                               "client_id": env["SHOPIFY_CLIENT_ID"],
                               "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r


TARGETS = ["bath-and-laundry-bathroom-storage", "bath-accessories-cat2",
           "office-storage-light", "holiday-light-storage",
           "fall-gifts", "fall-kitchen-textiles", "farmhouse-dining",
           "contemporary-dining", "mcm-dining"]

ids = {}
for h in TARGETS:
    q = 'query($h:String!){ collectionByHandle(handle:$h){ id handle title productsCount{count} ruleSet{ rules{column relation condition} } } }'
    try:
        c = gql(q, {"h": h})["data"]["collectionByHandle"]
    except Exception as e:
        print("ERR", h, str(e)[:80]); continue
    if c:
        ids[c["id"]] = (c["handle"], c["title"], c["productsCount"]["count"],
                        len((c["ruleSet"] or {}).get("rules") or []))
print("resolved %d/%d handles" % (len(ids), len(TARGETS)))
for k, v in ids.items():
    print("  %-38s %-40s n=%-5d rules=%d" % (v[0], v[1][:40], v[2], v[3]))

Q = """
query($cursor:String){
  menus(first:50, after:$cursor){
    pageInfo{hasNextPage endCursor}
    nodes{ handle title items{ title type resourceId items{ title type resourceId items{ title type resourceId } } } }
  }
}"""
cur, menus = None, []
while True:
    r = gql(Q, {"cursor": cur})["data"]["menus"]
    menus += r["nodes"]
    if not r["pageInfo"]["hasNextPage"]:
        break
    cur = r["pageInfo"]["endCursor"]

hits = []
for m in menus:
    stack = list(m["items"])
    while stack:
        it = stack.pop()
        rid = str(it.get("resourceId") or "")
        if rid in ids:
            hits.append((m["handle"], it.get("title"), ids[rid][0]))
        stack.extend(it.get("items") or [])
print("\nmenu hits:", len(hits))
for h in hits:
    print("  MENU %-26s item=%-30s -> %s" % h)
