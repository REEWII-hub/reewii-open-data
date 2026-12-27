# -*- coding: utf-8 -*-
"""Fetch current MAIN theme menu snippets and locate the loops that emit level-2/3 links."""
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


Q = """query($id:ID!){ theme(id:$id){ files(first:10, filenames:["snippets/mega-menu.liquid","snippets/drawer-menu.liquid","snippets/menu-item-image.liquid","sections/header.liquid"]){ nodes{ filename size body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
nodes = gql(Q, {"id": env["SHOPIFY_THEME_ID"]})["data"]["theme"]["files"]["nodes"]
for n in nodes:
    fn = n["filename"].replace("/", "__")
    io.open(BASE + r"\dist\live_" + fn, "w", encoding="utf-8").write(n["body"]["content"])
    c = n["body"]["content"]
    print("%-35s size %6d | for-loops %d | limit: %d | lv-3 %d" % (
        n["filename"], n["size"], len(re.findall(r"{%-? for ", c)),
        len(re.findall(r"limit:", c)), c.count("lv-3")))

