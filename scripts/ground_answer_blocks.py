# -*- coding: utf-8 -*-
"""Pull grounding data for 20 collection answer blocks: count, title dimension range, samples."""
import io, json, re, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials",
                            "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r


HANDLES = ["living-room-sofas-and-sectionals", "bedroom-beds-and-bed-frames",
           "dining-and-kitchen-chairs-stools-and-benches", "storage-shelving-and-bookcases",
           "lighting-string-and-led-lights", "bedding-and-textiles",
           "home-office-desks-and-workstations", "outdoor-and-garden",
           "wall-decor-and-plaques", "dressers", "accent-tables",
           "bar-carts-and-serving-carts", "planters-and-pots", "baskets-bins-and-chests",
           "bath-and-laundry-bath-textiles", "home-d-cor-home-fragrance",
           "artificial-plants-and-trees", "bedroom-mattresses-and-bases",
           "coffee-tables", "nightstands"]

Q = """query($h:String!){ collectionByHandle(handle:$h){ id handle title
 metafield(namespace:"custom", key:"answer_block"){ value }
 productsCount{count}
 products(first:100){ nodes{ title productType priceRangeV2{ minVariantPrice{ amount } } } } } }"""

out = []
for h in HANDLES:
    c = gql(Q, {"h": h})["data"]["collectionByHandle"]
    if not c:
        print("MISSING", h); continue
    titles = [p["title"] or "" for p in c["products"]["nodes"]]
    types = [p["productType"] or "" for p in c["products"]["nodes"]]
    nums = []
    for t in titles:
        for m in re.findall(r"(\d{1,3}(?:\.\d{1,2})?)\s*(?:\"|''|in\b|inch)", t):
            try:
                v = float(m)
            except ValueError:
                continue
            if 5 <= v <= 130:
                nums.append(v)
    prices = [float(p["priceRangeV2"]["minVariantPrice"]["amount"]) for p in c["products"]["nodes"]
              if p["priceRangeV2"] and p["priceRangeV2"]["minVariantPrice"]]
    rec = {"handle": c["handle"], "title": c["title"], "n": c["productsCount"]["count"],
           "has_block": bool(c["metafield"]), "id": c["id"],
           "dim_min": min(nums) if nums else None, "dim_max": max(nums) if nums else None,
           "dim_n": len(nums),
           "price_min": min(prices) if prices else None, "price_max": max(prices) if prices else None,
           "types": sorted(set(t for t in types if t))[:5],
           "samples": titles[:4]}
    out.append(rec)
    print("%-46s n=%-5d dims %s-%s (%d)  types=%s" % (rec["handle"][:46], rec["n"], rec["dim_min"],
                                                      rec["dim_max"], rec["dim_n"], rec["types"][:2]))
    for s in rec["samples"]:
        print("      ", s[:96])

io.open(BASE + r"\dist\answer_block_grounding.json", "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))
print("\nsaved -> dist\\answer_block_grounding.json")
