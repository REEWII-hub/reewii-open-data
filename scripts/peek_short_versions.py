# -*- coding: utf-8 -*-
"""Print each data page's 'The short version' passage + agents.md citation passages."""
import io, json, re, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
cfg = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip()
SHOP, VER = cfg["SHOPIFY_SHOP"], cfg["SHOPIFY_API_VERSION"]
tok = json.load(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP,
    data=json.dumps({"client_id": cfg["SHOPIFY_CLIENT_ID"],
                     "client_secret": cfg["SHOPIFY_CLIENT_SECRET"],
                     "grant_type": "client_credentials"}).encode(),
    headers={"Content-Type": "application/json"}), timeout=60))["access_token"]
URL = "https://%s/admin/api/%s/graphql.json" % (SHOP, VER)


def gql(q, v=None):
    req = urllib.request.Request(URL, data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json",
                                          "X-Shopify-Access-Token": tok})
    return json.load(urllib.request.urlopen(req, timeout=90))


handles = ["furniture-clearance-dimensions", "mattress-sizes", "sofa-sizes",
           "dining-table-sizes", "closet-depth-sizes", "rug-sizes", "open-data"]
q = """query($q:String!){pages(first:5,query:$q){nodes{handle body}}}"""
for h in handles:
    res = gql(q, {"q": "handle:%s" % h})
    n = res["data"]["pages"]["nodes"][0]
    b = re.sub(r"<[^>]+>", " ", n["body"])
    b = re.sub(r"\s+", " ", b)
    i = b.lower().find("the short version")
    print("=" * 78)
    print(h, "| has short version:", i >= 0)
    if i >= 0:
        print(b[i:i + 900])
    else:
        print("HEAD:", b[:700])
