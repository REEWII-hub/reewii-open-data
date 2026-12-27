# -*- coding: utf-8 -*-
"""Count stale version labels across data pages, cite page, agents.md template."""
import io, json, re, urllib.request, urllib.parse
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


Q = """query($q:String!){ pages(first:3, query:$q){ nodes{ handle body } } }"""
pages = json.load(io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\pages_index.json",
                          encoding="utf-8"))
targets = [p["handle"] for p in pages if p["tpl"] in ("furniture-data", "open-data")] + ["cite-reewii-open-data"]
total = 0
for h in targets:
    node = next((n for n in gql(Q, {"q": "handle:" + h})["data"]["pages"]["nodes"] if n["handle"] == h), None)
    if not node:
        print(h, "missing")
        continue
    n1 = len(re.findall(r"1\.0\.0", node["body"]))
    total += n1
    if n1:
        ctx = [m.start() for m in re.finditer(r"1\.0\.0", node["body"])][:3]
        print("%-40s hits %2d  e.g. %s" % (h, n1, [re.sub(r"\s+", " ", node["body"][max(0, i - 60):i + 20]) for i in ctx][:2]))
print("\ntotal stale '1.0.0' in page bodies:", total)
tpl = io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\theme_all\templates__agents.md.liquid",
              encoding="utf-8").read()
print("agents.md '1.0.0' hits:", len(re.findall(r"1\.0\.0", tpl)))
