# -*- coding: utf-8 -*-
"""Pick high-value products that lack a meta description: rich PDP copy, inside a top collection."""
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
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:200])
    return r


aud = json.load(io.open(BASE + r"\dist\product_title_audit.json", encoding="utf-8"))
missing = aud["issues"]["no_meta_desc"]
print("products without meta description:", len(missing))

# rich copy first: fetch descriptionHtml length for the first 3000 missing, keep the longest
Q = """query($ids:[ID!]!){ nodes(ids:$ids){ ... on Product { id handle title productType
 descriptionHtml priceRangeV2{minVariantPrice{amount}} } } }"""
rows = []
for i in range(0, min(len(missing), 4000), 50):
    chunk = [m["id"] for m in missing[i:i + 50]]
    for n in gql(Q, {"ids": chunk})["data"]["nodes"]:
        if not n:
            continue
        rows.append({"id": n["id"], "handle": n["handle"], "title": n["title"],
                     "type": n["productType"], "desc_len": len(n["descriptionHtml"] or ""),
                     "price": float(n["priceRangeV2"]["minVariantPrice"]["amount"])})
    if i % 500 == 0:
        print("  ...", len(rows), flush=True)
    time.sleep(0.05)

rich = sorted([r for r in rows if r["desc_len"] >= 700], key=lambda r: -r["desc_len"])
print("of %d scanned, %d have PDP copy >= 700 chars" % (len(rows), len(rich)))
io.open(BASE + r"\dist\meta_desc_candidates.json", "w", encoding="utf-8").write(
    json.dumps(rich[:400], ensure_ascii=False, indent=1))
for r in rich[:12]:
    print("   %-42s %-4d %-18s $%s" % (r["handle"][:42], r["desc_len"], (r["type"] or "-")[:18], r["price"]))
