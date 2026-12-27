# -*- coding: utf-8 -*-
import io, json, urllib.parse, urllib.request
env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


HANDLES = ["sectionals", "dining-tables", "bed-frames", "kitchen-islands-carts",
           "apartment-sofas", "home-office-desks", "bar-stools", "tv-stands-and-media",
           "dining-chairs", "rugs"]
q = '{ collections(first: 20, query: %s) { nodes { id handle title descriptionHtml productsCount { count } } } }' % json.dumps(
    " OR ".join("handle:%s" % h for h in HANDLES))
nodes = gql(q)["collections"]["nodes"]
out = {}
for n in sorted(nodes, key=lambda x: HANDLES.index(x["handle"])):
    d = n["descriptionHtml"] or ""
    out[n["handle"]] = d
    print("== %-22s products=%-5s chars=%-5d apt=%s ada=%s" % (
        n["handle"], n["productsCount"]["count"], len(d),
        d.count("apartment-furniture-clearance-chart"), d.count("ada-vs-design-guideline-clearance")))
    print("   TAIL:", d[-220:].replace("\n", " "))
json.dump(out, io.open("dist/collection_desc_before.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
