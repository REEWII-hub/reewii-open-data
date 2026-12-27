# -*- coding: utf-8 -*-
"""1) what rw-home-schema emits; 2) which pages carry 'The short version' and their answer_block state."""
import io, json, urllib.request, re

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
cfg = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip()
SHOP, VER, THEME = cfg["SHOPIFY_SHOP"], cfg["SHOPIFY_API_VERSION"], cfg["SHOPIFY_THEME_ID"]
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


r = gql("""query($id:ID!,$f:[String!]!){theme(id:$id){files(filenames:$f){nodes{filename
 body{... on OnlineStoreThemeFileBodyText{content}}}}}}""",
        {"id": THEME, "f": ["snippets/rw-home-schema.liquid"]})
body = r["data"]["theme"]["files"]["nodes"][0]["body"]["content"]
io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\live_snippets__rw-home-schema.liquid",
        "w", encoding="utf-8").write(body)
print("rw-home-schema chars:", len(body), "| has ItemList:", "ItemList" in body)

# which data pages have the short version / answer_block
handles = ("furniture-clearance-dimensions,mattress-sizes,sofa-sizes,dining-table-sizes,closet-depth-sizes,"
           "rug-sizes,open-data").split(",")
q = """query($q:String!){pages(first:30,query:$q){nodes{id handle title
  body
  mf:metafield(namespace:"custom",key:"answer_block"){value}
  mf2:metafield(namespace:"custom",key:"answer_note"){value}}}}"""
for h in handles:
    res = gql(q, {"q": "handle:%s" % h})
    if "errors" in res:
        print(h, "ERR", res["errors"][:1]); continue
    for n in res["data"]["pages"]["nodes"]:
        b = n["body"] or ""
        print("%-34s %-42s shortversion=%-5s ab=%-5s note=%-5s bodychars=%d" % (
            n["handle"], n["title"][:40], "The short version" in b,
            bool(n["mf"]), bool(n["mf2"]), len(b)))
