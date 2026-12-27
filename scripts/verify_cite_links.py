# -*- coding: utf-8 -*-
"""Verify the cite link on all 28 data pages + where /llms.txt is served from."""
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
targets = [p["handle"] for p in pages if p["tpl"] in ("furniture-data", "open-data")]
ok, bad = [], []
for h in targets:
    node = next((n for n in gql(Q, {"q": "handle:" + h})["data"]["pages"]["nodes"] if n["handle"] == h), None)
    if node and 'href="/pages/cite-reewii-open-data"' in node["body"] and "How to cite this dataset" in node["body"]:
        ok.append(h)
    else:
        bad.append(h)
print("cite link present: %d/%d" % (len(ok), len(targets)), "missing:", bad)

req = urllib.request.Request("https://reewii.com/llms.txt", headers={"User-Agent": "Mozilla/5.0"})
try:
    r = urllib.request.urlopen(req, timeout=30)
    txt = r.read().decode("utf-8", "ignore")
    print("llms.txt", r.status, len(txt), "| x-shopify-stage:", r.headers.get("x-shopify-stage"),
          "| cite mention:", txt.count("cite"))
except Exception as e:
    print("llms.txt err", e)
