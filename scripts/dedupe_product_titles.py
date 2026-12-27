# -*- coding: utf-8 -*-
"""Differentiate products that share an identical title, using the variant option that is unique
inside each duplicate group (Letter / Number / Color / Scent ...).
Usage: python dedupe_product_titles.py [--apply]"""
import io, json, re, sys, time, urllib.request, urllib.parse
from collections import defaultdict

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
APPLY = "--apply" in sys.argv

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


def gql(q, v=None, retries=3):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    for i in range(retries):
        try:
            req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                         headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
            r = json.loads(urllib.request.urlopen(req, timeout=90).read())
            if "errors" in r:
                raise RuntimeError(json.dumps(r["errors"])[:200])
            return r
        except Exception:
            if i == retries - 1:
                raise
            time.sleep(2 + 2 * i)


INDEX = BASE + r"\dist\product_variant_index.json"
try:
    rows = json.load(io.open(INDEX, encoding="utf-8"))
    print("index cache:", len(rows))
except FileNotFoundError:
    Q = """query($after:String){ products(first:250, after:$after){ pageInfo{hasNextPage endCursor}
     edges{ node{ id handle title
       variants(first:1){ edges{ node{ selectedOptions{ name value } } } } } } } }"""
    rows, after, page = [], None, 0
    while True:
        d = gql(Q, {"after": after})["data"]["products"]
        for e in d["edges"]:
            n = e["node"]
            opts = n["variants"]["edges"][0]["node"]["selectedOptions"] if n["variants"]["edges"] else []
            rows.append({"id": n["id"], "handle": n["handle"], "title": n["title"],
                         "opts": {o["name"]: o["value"] for o in opts}})
        page += 1
        if page % 25 == 0:
            print("  ...", len(rows), flush=True)
        if not d["pageInfo"]["hasNextPage"]:
            break
        after = d["pageInfo"]["endCursor"]
    io.open(INDEX, "w", encoding="utf-8").write(json.dumps(rows, ensure_ascii=False))
print("products indexed:", len(rows))

groups = defaultdict(list)
for r in rows:
    groups[r["title"].strip().lower()].append(r)
dups = {t: g for t, g in groups.items() if len(g) > 1}
print("duplicate groups:", len(dups), "| products involved:", sum(len(g) for g in dups.values()))

PLAN, skipped = [], defaultdict(int)
for t, g in dups.items():
    # find an option name whose values are unique across the group
    names = set()
    for r in g:
        names |= set(r["opts"].keys())
    chosen = None
    for name in names:
        vals = [r["opts"].get(name) for r in g]
        if all(vals) and len(set(v.lower() for v in vals)) == len(g):
            chosen = name
            break
    if not chosen:
        skipped["no unique option"] += 1
        continue
    for r in g:
        val = r["opts"][chosen]
        base = re.sub(r"\s*[,|–-]\s*$", "", r["title"].strip())
        if val.lower() in base.lower():
            skipped["value already in title"] += 1
            continue
        new = "%s, %s" % (base, val)
        if len(new) > 130:
            new = "%s (%s)" % (base[:130 - len(val) - 4].rstrip(" ,-"), val)
        PLAN.append({"id": r["id"], "handle": r["handle"], "option": chosen,
                     "value": val, "old": r["title"], "new": new})

print("planned rewrites:", len(PLAN), "| skipped groups:", dict(skipped))
for p in PLAN[:15]:
    print("   %-40s %-8s %-10s -> ...%s" % (p["handle"][:40], p["option"][:8], p["value"][:10], p["new"][-34:]))

if not APPLY:
    io.open(BASE + r"\dist\product_dup_title_plan.json", "w", encoding="utf-8").write(
        json.dumps(PLAN, ensure_ascii=False, indent=1))
    print("\ndry run saved; re-run with --apply")
    sys.exit(0)

UPD = """mutation($product:ProductUpdateInput!){ productUpdate(product:$product){
 product{ id title } userErrors{field message} } }"""
existing = {}
for r in rows:
    existing.setdefault(r["title"].strip().lower(), set()).add(r["id"])
guarded = []
for p in PLAN:
    clash = existing.get(p["new"].strip().lower(), set()) - {p["id"]}
    if clash:
        skipped["would collide"] += 1
        continue
    guarded.append(p)
print("after collision guard:", len(guarded), "| skipped:", dict(skipped))
PLAN = guarded

ok, err = 0, 0
for p in PLAN:
    try:
        r = gql(UPD, {"product": {"id": p["id"], "title": p["new"]}})
        ue = r["data"]["productUpdate"]["userErrors"]
        got = (r["data"]["productUpdate"]["product"] or {}).get("title", "")
    except RuntimeError as e:
        print("  FAIL", p["handle"][:32], str(e)[:80]); err += 1; continue
    if ue or got != p["new"]:
        print("  FAIL", p["handle"][:32], json.dumps(ue)[:80]); err += 1
    else:
        ok += 1
    time.sleep(0.12)
print("\nrewritten: %d, errors: %d" % (ok, err))
io.open(BASE + r"\dist\product_dup_title_applied.json", "w", encoding="utf-8").write(
    json.dumps(PLAN, ensure_ascii=False, indent=1))
