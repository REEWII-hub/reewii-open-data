# -*- coding: utf-8 -*-
import io, json, re, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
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


files = ["snippets/mega-menu.liquid", "snippets/drawer-menu.liquid",
         "snippets/menu-item-image.liquid", "snippets/menu-item.liquid",
         "snippets/tree-menu.liquid", "snippets/menu-promotion-block.liquid"]
Q = """query($id:ID!, $f:[String!]){ theme(id:$id){ files(first:10, filenames:$f){ nodes{
  filename size body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
nodes = gql(Q, {"id": env["SHOPIFY_THEME_ID"], "f": files})["data"]["theme"]["files"]["nodes"]
for n in nodes:
    c = n["body"]["content"]
    io.open(BASE + r"\dist\live_" + n["filename"].replace("/", "__"), "w", encoding="utf-8").write(c)
    print(n["filename"], "chars", len(c), "| for", len(re.findall(r"{%-?\s*for\s", c)),
          "| limit", c.count("limit:"), "| children", c.count("childlink"), "| grandchildren",
          c.count("grandchildlink"))
