# -*- coding: utf-8 -*-
"""Re-verify the 8 duplicate pairs before touching anything (counts + overlap)."""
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


PAIRS = [("bathroom-storage", "bath-and-laundry-bathroom-storage"),
         ("bath-accessories-cat2", "lighting-bulbs-and-accessories"),
         ("office-storage-light", "holiday-light-storage"),
         ("fall-gifts", "fall-gift-basket"),
         ("fall-kitchen-textiles", "fall-dish-cloths-dish-towels"),
         ("farmhouse-kitchen", "farmhouse-dining"),
         ("contemporary-kitchen", "contemporary-dining"),
         ("mcm-kitchen", "mcm-dining")]

Q = """query($h:String!){ collectionByHandle(handle:$h){ id handle title
 descriptionHtml productsCount{count} products(first:250){nodes{id}} } }"""


def get(h):
    r = gql(Q, {"h": h})["data"]["collectionByHandle"]
    if not r:
        return None
    return {"id": r["id"], "handle": r["handle"], "title": r["title"],
            "desc_len": len(r["descriptionHtml"] or ""),
            "n": r["productsCount"]["count"],
            "ids": set(p["id"] for p in r["products"]["nodes"])}


out = []
for a, b in PAIRS:
    ca, cb = get(a), get(b)
    if not ca or not cb:
        print("%-32s -> %-36s  MISSING (%s / %s)" % (a, b, bool(ca), bool(cb)))
        out.append({"retire": a, "keep": b, "ok": False})
        continue
    inter = ca["ids"] & cb["ids"]
    pct = 100.0 * len(inter) / max(1, len(ca["ids"]))
    print("%-28s n=%-4d desc=%-6d | %-34s n=%-4d desc=%-6d | overlap %d/%d = %.0f%%"
          % (a, ca["n"], ca["desc_len"], b, cb["n"], cb["desc_len"], len(inter), len(ca["ids"]), pct))
    out.append({"retire": a, "keep": b, "retire_id": ca["id"], "keep_id": cb["id"],
                "retire_n": ca["n"], "keep_n": cb["n"], "overlap_pct": round(pct), "ok": True})

io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\dup_pair_verify.json",
        "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
print("\nsaved -> dist\\dup_pair_verify.json")
