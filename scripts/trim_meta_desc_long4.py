# -*- coding: utf-8 -*-
"""Trim the 4 meta descriptions that ran past 160 characters."""
import io, json, time, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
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
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r


plan = json.load(io.open(BASE + r"\dist\product_meta_desc_batch1.json", encoding="utf-8"))
FIX = {
 "5-piece-counter-height-table-set":
   "Counter-height five-piece set: one table and four chairs at 36-inch height. Good where a kitchen needs seating without a dining footprint; check legroom.",
 "dining-room-furniture-simple-6pc-set":
   "Six-piece dining set on a solid wood table with four side chairs and one bench. The bench tucks away to save floor space; check its length to the table.",
 "kudai-storage-cabinet-with-5-shelves":
   "Wenge storage cabinet with five open shelves for books and display. A low, modern footprint for a living room wall or office; anchor it if it is tall.",
 "amara-nightstand-end-table-side-table":
   "Black nightstand with two open shelves on four legs that doubles as an end table. Open storage keeps a small bedroom airy; check shelf height.",
}
UPD = """mutation($product:ProductUpdateInput!){ productUpdate(product:$product){
 product{ id seo{description} } userErrors{field message} } }"""
for prefix, d in FIX.items():
    row = next((p for p in plan if p["handle"].startswith(prefix)), None)
    if not row:
        print("no row for", prefix); continue
    d = " ".join(d.split())
    r = gql(UPD, {"product": {"id": row["id"], "seo": {"description": d}}})
    ue = r["data"]["productUpdate"]["userErrors"]
    got = ((r["data"]["productUpdate"]["product"] or {}).get("seo") or {}).get("description", "")
    print("%3d  %-46s %s" % (len(d), prefix[:46], "OK" if not ue and got.strip() == d else "FAIL"))
    row["desc"], row["chars"] = d, len(d)
    time.sleep(0.15)

io.open(BASE + r"\dist\product_meta_desc_batch1.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
print("max length now:", max(p["chars"] for p in plan))
