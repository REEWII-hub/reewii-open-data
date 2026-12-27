# -*- coding: utf-8 -*-
"""Normalise the remaining '- ReeWii' suffix to ' | ReeWii' (dry run unless --apply)."""
import io, json, re, sys
import rwsock

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(BASE + r"\..\reewii-seo\.env", encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]

import urllib.request, urllib.parse
body = urllib.parse.urlencode({"grant_type": "client_credentials",
                               "client_id": env["SHOPIFY_CLIENT_ID"],
                               "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
req = urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body)
TOK = json.loads(urllib.request.urlopen(req, timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK,
                                          "Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


Q = """query($c:String){ collections(first:250, after:$c){
  pageInfo{hasNextPage endCursor} nodes{ id handle seo{title} } } }"""
rows, cur = [], None
while True:
    d = gql(Q, {"c": cur})["data"]["collections"]
    rows += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

HY = re.compile(r"\s*[-–—]\s*reewii\s*$", re.I)
plan, too_long = [], []
for n in rows:
    t = (n["seo"]["title"] or "").strip()
    if not t or not HY.search(t):
        continue
    new = HY.sub(" | ReeWii", t)
    if len(new) > 60:
        too_long.append((n["handle"], len(t), len(new), t, new))
        continue
    plan.append({"id": n["id"], "handle": n["handle"], "old": t, "new": new})

print("hyphen-suffix titles:", len(plan) + len(too_long), "| safe to rewrite:", len(plan),
      "| would exceed 60:", len(too_long))
lens = sorted(len(p["new"]) for p in plan)
if lens:
    print("new length min/max:", lens[0], lens[-1])
for x in too_long[:10]:
    print("  TOOLONG", x[0], x[1], "->", x[2])

# collisions with titles that already equal the target string
live = {(n["seo"]["title"] or "").strip().lower() for n in rows}
clash = [p for p in plan if p["new"].lower() in live]
print("would collide with an existing title:", len(clash))
for c in clash[:8]:
    print("   ", c["handle"], "->", c["new"])

if "--apply" in sys.argv:
    MU = """mutation($m:[MetafieldsSetInput!]!){
      metafieldsSet(metafields:$m){ metafields{key value} userErrors{field message} } }"""
    ok = err = 0
    for p in plan:
        res = gql(MU, {"m": [{"ownerId": p["id"], "namespace": "global", "key": "title_tag",
                              "type": "single_line_text_field", "value": p["new"]}]})
        if res.get("data", {}).get("metafieldsSet", {}).get("userErrors") or "errors" in res:
            err += 1; print("  FAIL", p["handle"], json.dumps(res)[:140])
        else:
            ok += 1
    print("suffix normalised:", ok, "errors:", err)
    io.open(BASE + r"\dist\suffix_normalise_plan.json", "w", encoding="utf-8").write(
        json.dumps(plan, ensure_ascii=False, indent=1))
