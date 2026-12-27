# -*- coding: utf-8 -*-
"""检查 /pages/open-data 与几个关键页是否已链到两个新页"""
import io, json, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"]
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


Q = """query($q:String!){ pages(first:5, query:$q){ nodes{ id handle body updatedAt } } }"""
D = """query{ collections(first:1, query:"handle:sofas"){ nodes{ id handle descriptionHtml } } }"""

for h in ["open-data", "furniture-clearance-dimensions", "bedroom-circulation"]:
    node = gql(Q, {"q": "handle:" + h})["data"]["pages"]["nodes"]
    node = next((n for n in node if n["handle"] == h), None)
    if not node:
        print(h, "NOT FOUND")
        continue
    print(h, node["id"], "len", len(node["body"]),
          "| apt:", node["body"].count("apartment-furniture-clearance-chart"),
          "| ada:", node["body"].count("ada-vs-design-guideline-clearance"))

c = gql(D)["data"]["collections"]["nodes"]
if c:
    d = c[0]["descriptionHtml"]
    print("sofas collection", c[0]["id"], "desc len", len(d),
          "| apt:", d.count("apartment-furniture-clearance-chart"),
          "| ada:", d.count("ada-vs-design-guideline-clearance"))
    print("  tail:", d[-300:].replace("\n", " "))
