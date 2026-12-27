# -*- coding: utf-8 -*-
"""Trim over-long product titles at a natural clause boundary (they were cut mid-word at 160 chars)
and shorten the single over-long product SEO title.
Usage: python fix_long_product_titles.py [--apply]"""
import io, json, re, sys, time, urllib.request, urllib.parse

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


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(r, timeout=60).read()) if False else json.loads(
        urllib.request.urlopen(req, timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r


aud = json.load(io.open(BASE + r"\dist\product_title_audit.json", encoding="utf-8"))

TARGET = 120


def trim(t, target=TARGET):
    """Cut only at a real clause boundary (, | -) so nothing ends mid-phrase."""
    if len(t) <= target:
        return t
    head = t[:target + 20]
    cut = max(head.rfind(", "), head.rfind(" | "), head.rfind(" - "))
    if cut < 45:
        return t
    return t[:cut].rstrip(" ,-|/;:")


plan = []
for p in aud["issues"]["long_title"]:
    new = trim(p["title"])
    if new != p["title"] and len(new) >= 25:
        plan.append({"id": p["id"], "handle": p["handle"], "old": p["title"], "new": new,
                     "kind": "title"})

SEO_FIX = [{
    "handle": "hot-water-dispenser-electric-t",
    "new": "Hot Water Dispenser, 4 Temp Presets | ReeWii",
}]

print("title trims:", len(plan))
for x in plan[:12]:
    print("  %3d -> %3d  %-30s %r" % (len(x["old"]), len(x["new"]), x["handle"][:30], x["new"][-40:]))

if not APPLY:
    io.open(BASE + r"\dist\product_long_title_plan.json", "w", encoding="utf-8").write(
        json.dumps({"trims": plan, "seo": SEO_FIX}, ensure_ascii=False, indent=1))
    print("\ndry run saved; re-run with --apply")
    sys.exit(0)

UPD = """mutation($product:ProductUpdateInput!){ productUpdate(product:$product){
 product{ id title } userErrors{field message} } }"""
ok, err = 0, 0
for x in plan:
    r = gql(UPD, {"product": {"id": x["id"], "title": x["new"]}})
    ue = r["data"]["productUpdate"]["userErrors"]
    got = (r["data"]["productUpdate"]["product"] or {}).get("title", "")
    if ue or got != x["new"]:
        print("  FAIL", x["handle"][:30], json.dumps(ue)[:90]); err += 1
    else:
        ok += 1
    time.sleep(0.15)

SEO = """mutation($product:ProductUpdateInput!){ productUpdate(product:$product){
 product{ id seo{title} } userErrors{field message} } }"""
for s in SEO_FIX:
    Q = 'query($h:String!){ productByHandle(handle:$h){ id seo{title} } }'
    p = gql(Q, {"h": s["handle"]})["data"]["productByHandle"]
    r = gql(SEO, {"product": {"id": p["id"], "seo": {"title": s["new"]}}})
    print("seo:", s["handle"], r["data"]["productUpdate"]["userErrors"] or
          r["data"]["productUpdate"]["product"]["seo"]["title"])

print("\ntitles trimmed: %d, errors: %d" % (ok, err))
io.open(BASE + r"\dist\product_long_title_applied.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
