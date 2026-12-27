# -*- coding: utf-8 -*-
"""收紧剩余集合 meta description 到 120–158 字符。用法：python fix_collection_meta.py [apply]"""
import io, json, os, sys, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
MODE = (sys.argv[1] if len(sys.argv) > 1 else "plan").lower()
env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
os.environ["HTTPS_PROXY"] = os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


rows, cur = [], None
while True:
    after = ', after: "%s"' % cur if cur else ""
    c = gql('{ collections(first: 100%s) { pageInfo { hasNextPage endCursor } nodes { id handle title '
            'productsCount { count } seo { description } } } }' % after)["collections"]
    rows += [{"id": x["id"], "handle": x["handle"], "title": x["title"],
              "count": x["productsCount"]["count"], "meta": x["seo"]["description"] or ""} for x in c["nodes"]]
    if not c["pageInfo"]["hasNextPage"]:
        break
    cur = c["pageInfo"]["endCursor"]

EXCL = set("big-sale on-sale-now sale new-in other w5281-product office-storage-wreath accessories-装饰 "
           "other-everything-else top-deals featured-deals decor-accents-cat2".split())

T = ["{t}: {n} pieces with dimensions and clearance listed. Figures from ReeWii open data.",
     "{t} — {n} options, each with width, depth and height. Sizing figures from ReeWii open data.",
     "Shop {t}: {n} pieces, sizes and clearance noted. Measurements from ReeWii open data.",
     "{t}: {n} pieces measured in inches and cm. Fit notes cite ReeWii open data.",
     "{t} at ReeWii: {n} pieces, dimensions plus clearance. Open data behind every figure."]

CLAUSE = [
    "Each listing carries width, depth and height plus the fit notes for a real room.",
    "Sizes are given in inches with centimetres in brackets, backed by citable open data.",
    "Fit notes say what to leave clear around the piece before you order.",
    "Measurements come from ReeWii open data, CC BY 4.0, with a DOI you can cite.",
    "Clearance to keep free is stated per piece, not hidden in a PDF.",
    "Open-data sizing, room-tested fit notes, one question answered per page.",
]

plan = []
for r in rows:
    L = len(r["meta"])
    if 110 <= L <= 165 or r["handle"] in EXCL:
        continue
    n = r["count"] if r["count"] else 0
    t = r["title"]
    txt = "%s: %d pieces." % (t, n)
    rot = sum(ord(ch) for ch in r["handle"]) % len(CLAUSE)
    order = CLAUSE[rot:] + CLAUSE[:rot]
    for c in order:
        if len(txt) + 1 + len(c) <= 158:
            txt = txt + " " + c
        if len(txt) >= 122:
            break
    if len(txt) < 118:
        txt = txt + " Sizes in inches, cm in brackets."
    if len(txt) > 160:
        txt = txt[:157].rsplit(" ", 1)[0] + "."
    plan.append({"id": r["id"], "handle": r["handle"], "old": r["meta"], "old_len": L,
                 "meta": txt, "len": len(txt)})

print("to fix:", len(plan), "| len range:", min(p["len"] for p in plan) if plan else 0,
      max(p["len"] for p in plan) if plan else 0)
for p in plan[:8]:
    print("  %-32s %3d -> %3d  %s" % (p["handle"], p["old_len"], p["len"], p["meta"]))
json.dump(plan, io.open(os.path.join(ROOT, "dist", "_coll_meta_fix.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

if MODE == "apply":
    ok, bad = 0, []
    MUT = '''mutation u($input: CollectionInput!) { collectionUpdate(input: $input) {
      collection { handle } userErrors { field message } } }'''
    for p in plan:
        d = gql(MUT, {"input": {"id": p["id"], "seo": {"description": p["meta"]}}})["collectionUpdate"]
        if d["userErrors"]:
            bad.append((p["handle"], d["userErrors"]))
        else:
            ok += 1
    print("APPLIED ok:", ok, "| failed:", len(bad))
    for x in bad[:5]:
        print("  FAIL", x)
