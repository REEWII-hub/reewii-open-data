# -*- coding: utf-8 -*-
"""Menu shape via Admin API: how many sub-links each top-level item carries."""
import io, json, urllib.parse, urllib.request

ENV = {}
for line in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line = line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"]
data = urllib.parse.urlencode({"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                               "grant_type": "client_credentials"}).encode()
tok = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=data,
    headers={"Content-Type": "application/x-www-form-urlencoded"}), timeout=40).read())["access_token"]

q = {"query": "{ menus(first: 20) { nodes { handle title items { title url items { title items { title } } } } } }"}
r = urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=json.dumps(q).encode(),
    headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}), timeout=60)
d = json.loads(r.read())
if "data" not in d:
    print(json.dumps(d)[:800])
    raise SystemExit(1)
total2 = 0
for m in d["data"]["menus"]["nodes"]:
    tops = m["items"]
    print("\nmenu: %s (%s) top-level %d" % (m["handle"], m["title"], len(tops)))
    for t in tops:
        n2 = len(t.get("items") or [])
        n3 = sum(len(x.get("items") or []) for x in (t.get("items") or []))
        total2 += n2 + n3
        print("   %-28s sub %3d  subsub %3d  %s" % (t["title"][:28], n2, n3, t["url"]))
print("\ntotal descendant links:", total2)
