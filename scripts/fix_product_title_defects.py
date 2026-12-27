# -*- coding: utf-8 -*-
"""Fix mechanical product-title defects: leading quote residue, double spaces, trailing punctuation.
Inch marks (' or " after a digit) are preserved. Usage: python fix_product_title_defects.py [--apply]"""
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
    r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r


aud = json.load(io.open(BASE + r"\dist\product_title_audit.json", encoding="utf-8"))
cand = {}
for k in ["quote", "space", "trail_punct"]:
    for p in aud["issues"][k]:
        cand[p["id"]] = p

LEAD = re.compile(r'^[\s"\'“”‘’`«»]+')
TRAIL = re.compile(r"[\s,;:\-–—\|/·]+$")


def clean(t):
    new = LEAD.sub("", t)
    new = re.sub(r"\s{2,}", " ", new).strip()
    # trailing punctuation, but never eat an inch mark that follows a digit
    while True:
        m = TRAIL.search(new)
        if not m:
            break
        new = new[:m.start()].rstrip()
    if re.search(r"\d[\"']$", new):
        pass
    return new.strip()


plan = []
for pid, p in cand.items():
    new = clean(p["title"])
    if not new or new == p["title"]:
        continue
    if len(new) < 8:
        continue
    plan.append({"id": pid, "handle": p["handle"], "old": p["title"], "new": new})

print("candidates:", len(plan))
for x in plan[:40]:
    print("  %-40s | head %r -> %r | tail %r -> %r" % (
        x["handle"][:40], x["old"][:14], x["new"][:14], x["old"][-18:], x["new"][-18:]))

if not APPLY:
    io.open(BASE + r"\dist\product_title_fix_plan.json", "w", encoding="utf-8").write(
        json.dumps(plan, ensure_ascii=False, indent=1))
    print("\ndry run, plan saved. re-run with --apply")
    sys.exit(0)

UPD = """mutation($product:ProductUpdateInput!){ productUpdate(product:$product){
 product{ id title } userErrors{field message} } }"""
ok, err = 0, 0
for x in plan:
    try:
        r = gql(UPD, {"product": {"id": x["id"], "title": x["new"]}})
        ue = r["data"]["productUpdate"]["userErrors"]
        got = (r["data"]["productUpdate"]["product"] or {}).get("title", "")
    except RuntimeError as e:
        print("  FAIL", x["handle"][:34], str(e)[:90]); err += 1; continue
    if ue or got != x["new"]:
        print("  FAIL", x["handle"][:34], json.dumps(ue)[:90], "|", got[:40]); err += 1
    else:
        ok += 1
    time.sleep(0.15)

print("\napplied: %d, errors: %d" % (ok, err))
io.open(BASE + r"\dist\product_title_fix_applied.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
