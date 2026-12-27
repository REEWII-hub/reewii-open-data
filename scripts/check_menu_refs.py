# -*- coding: utf-8 -*-
"""Pre-flight: which menus reference the duplicate-collection handles we plan to retire."""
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

Q = """
query($cursor:String){
  menus(first:50, after:$cursor){
    pageInfo{hasNextPage endCursor}
    nodes{ id handle title items{
      title type resourceId
      items{ title type resourceId }
    } }
  }
}"""
cur, menus = None, []
while True:
    r = gql(Q, {"cursor": cur})["data"]["menus"]
    menus += r["nodes"]
    if not r["pageInfo"]["hasNextPage"]:
        break
    cur = r["pageInfo"]["endCursor"]

print("menus:", len(menus))
hits = []
for m in menus:
    stack = list(m["items"])
    while stack:
        it = stack.pop()
        for k in ("resourceId", "title", "type"):
            v = str(it.get(k) or "")
            for t in TARGETS:
                if t in v:
                    hits.append((m["handle"], it.get("title"), t, it.get("type")))
        stack.extend(it.get("items") or [])
for h in hits:
    print("  MENU %-28s item=%-34s -> %s (%s)" % (h[0], str(h[1])[:34], h[2], h[3]))
if not hits:
    print("  no menu references any retirement candidate")

print("\nall menu handles:", ", ".join(m["handle"] for m in menus))
