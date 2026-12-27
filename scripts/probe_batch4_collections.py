# -*- coding: utf-8 -*-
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
G = ["coffee-tables", "coffee-table", "cribs", "nursery", "baby-nursery", "kids-furniture",
     "laundry-room", "laundry", "laundry-storage", "laundry-cabinets", "hallway", "entryway",
     "hall-trees", "closet-systems", "closets", "wardrobe-storage", "storage-benches",
     "apartment-furniture", "small-space-furniture", "living-room-furniture", "sofas", "beds",
     "bedroom-storage", "shoe-storage", "benches", "coat-racks", "space-saving-furniture"]
q = '{ collections(first: 40, query: %s) { nodes { handle productsCount { count } metafield(namespace:"custom", key:"answer_block") { value } } } }' % json.dumps(
    " OR ".join("handle:%s" % h for h in G))
r = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=json.dumps({"query": q}).encode(),
    headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
if "errors" in r:
    print(json.dumps(r["errors"])[:400])
for n in sorted(r["data"]["collections"]["nodes"], key=lambda x: -x["productsCount"]["count"]):
    print("%-28s %-6d block=%s" % (n["handle"], n["productsCount"]["count"], "YES" if n["metafield"] else "-"))
