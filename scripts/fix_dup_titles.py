# -*- coding: utf-8 -*-
"""Give the 11 duplicate-title pairs distinct, honest title tags (dry run unless --apply)."""
import io, json, sys
import rwsock

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(BASE + r"\..\reewii-seo\.env", encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]

import urllib.request, urllib.parse
body = urllib.parse.urlencode({"grant_type": "client_credentials",
                               "client_id": env["SHOPIFY_CLIENT_ID"],
                               "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
req = urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body)
TOK = json.loads(urllib.request.urlopen(req, timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK,
                                          "Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


# handle -> new title. The bigger/more canonical collection keeps the plain keyword;
# the parallel one gets the "shop by style / by type" intent so the two do not compete verbatim.
NEW = {
    "bedroom":              "Bedroom Furniture & Decor | ReeWii",
    "shop-bedroom":         "Shop Bedroom Furniture by Style & Type | ReeWii",
    "living-room":          "Living Room Furniture & Decor | ReeWii",
    "shop-living-room":     "Shop Living Room by Style & Seating Type | ReeWii",
    "office":               "Home Office Furniture & Desks | ReeWii",
    "home-office":          "Shop Home Office Furniture & Storage | ReeWii",
    "dining-kitchen":       "Dining & Kitchen Furniture | ReeWii",
    "dining-and-kitchen":   "Shop Dining & Kitchen Furniture & Decor | ReeWii",
    "lighting":             "Lighting & Lamps | ReeWii",
    "shop-lighting":        "Shop Lighting by Room & Fixture Type | ReeWii",
    "storage":              "Storage Furniture & Organizers | ReeWii",
    "shop-storage":         "Shop Storage & Organization by Type | ReeWii",
    "gift-wrap-storage":    "Gift Wrap Storage & Organizers | ReeWii",
    "holiday-gift-wrap-storage": "Holiday Gift Wrap Storage | ReeWii",
    "ornament-storage":     "Ornament Storage Boxes & Cases | ReeWii",
    "holiday-ornament-storage":  "Holiday Ornament Storage | ReeWii",
    "fall-tablescape":      "Fall Tablescape Decor | ReeWii",
    "fall-tablescape-dining":    "Fall Dining Table Decor & Tablescapes | ReeWii",
    "fall-kitchen":         "Fall Kitchen Decor & Textiles | ReeWii",
    "fall-kitchen-textiles":     "Fall Dish Towels & Kitchen Linens | ReeWii",
    "ice-cream-machines":   "Ice Cream Makers & Frozen Dessert Machines | ReeWii",
    "ice-cream-machines-1": "Ice Cream Machines & Soft Serve Makers | ReeWii",
}

Q = """query($c:String){ collections(first:250, after:$c){
  pageInfo{hasNextPage endCursor} nodes{ id handle seo{title} } } }"""
rows, cur = [], None
while True:
    d = gql(Q, {"c": cur})["data"]["collections"]
    rows += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]
byh = {n["handle"]: n for n in rows}

plan = []
for h, t in NEW.items():
    n = byh.get(h)
    if not n:
        print("  MISSING handle", h); continue
    if len(t) > 60:
        print("  TOO LONG", h, len(t), t); continue
    plan.append({"id": n["id"], "handle": h, "old": (n["seo"]["title"] or ""), "new": t})

live = {}
for n in rows:
    live.setdefault((n["seo"]["title"] or "").strip().lower(), []).append(n["handle"])
print("to write:", len(plan))
for p in plan:
    owners = [x for x in live.get(p["new"].lower(), []) if x != p["handle"]]
    print("  %-28s %-50s %2d%s" % (p["handle"], p["new"], len(p["new"]),
                                   "  CLASH with %s" % owners if owners else ""))

if "--apply" in sys.argv:
    MU = """mutation($m:[MetafieldsSetInput!]!){
      metafieldsSet(metafields:$m){ metafields{key value} userErrors{field message} } }"""
    ok = err = 0
    for p in plan:
        res = gql(MU, {"m": [{"ownerId": p["id"], "namespace": "global", "key": "title_tag",
                              "type": "single_line_text_field", "value": p["new"]}]})
        if res.get("data", {}).get("metafieldsSet", {}).get("userErrors") or "errors" in res:
            err += 1; print("  FAIL", p["handle"], json.dumps(res)[:140])
        else:
            ok += 1
    print("written:", ok, "errors:", err)
    io.open(BASE + r"\dist\dup_title_fix_plan.json", "w", encoding="utf-8").write(
        json.dumps(plan, ensure_ascii=False, indent=1))
