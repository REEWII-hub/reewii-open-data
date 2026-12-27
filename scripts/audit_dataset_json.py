# -*- coding: utf-8 -*-
"""Audit dataset_json metafields: keys, dateModified, version, license."""
import io, json, urllib.request, urllib.parse, re
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines() if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r


Q = """query($q:String!){ pages(first:3, query:$q){ nodes{ id handle
  metafield(namespace:"custom", key:"dataset_json"){ type value } } } }"""
pages = json.load(io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\pages_index.json",
                          encoding="utf-8"))
targets = [p for p in pages if p["tpl"] == "furniture-data"]
rows, raws = [], {}
for p in targets:
    node = next((n for n in gql(Q, {"q": "handle:" + p["handle"]})["data"]["pages"]["nodes"]
                 if n["handle"] == p["handle"]), None)
    mf = (node or {}).get("metafield")
    if not mf:
        rows.append((p["handle"], "NO METAFIELD", "", "", ""))
        continue
    try:
        d = json.loads(mf["value"])
    except Exception as e:
        rows.append((p["handle"], "BAD JSON " + str(e), "", "", ""))
        continue
    raws[p["handle"]] = d
    rows.append((p["handle"], d.get("@type"), d.get("dateModified", "-"),
                 (d.get("version") or d.get("sdDatePublished") or "-"), d.get("license", "-")))

for r in rows:
    print("%-42s %-10s dateModified=%-12s version=%-12s license=%s" % r)
print("\ntotal", len(rows), "| with dateModified:",
      sum(1 for r in rows if r[2] not in ("-", "")))
io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\dataset_json_current.json",
        "w", encoding="utf-8").write(json.dumps(raws, indent=1))
if raws:
    k = sorted(raws)[0]
    print("\nsample keys (%s): %s" % (k, list(raws[k].keys())))
