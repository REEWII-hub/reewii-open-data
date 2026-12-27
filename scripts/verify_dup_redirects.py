# -*- coding: utf-8 -*-
"""Verify the 5 redirects exist with the right targets, and retry the live 301 once with a browser UA."""
import io, json, ssl, time, urllib.request, urllib.parse

env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
body = urllib.parse.urlencode({"grant_type": "client_credentials",
                               "client_id": env["SHOPIFY_CLIENT_ID"],
                               "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r


applied = json.load(io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\dup_collection_301_applied.json", encoding="utf-8"))
Q = """query($q:String!){ urlRedirects(first:10, query:$q){ nodes{ id path target } } }"""
ok = 0
for it in applied:
    path = "/collections/" + it["retire"]
    nodes = gql(Q, {"q": 'path:"%s"' % path})["data"]["urlRedirects"]["nodes"]
    good = [n for n in nodes if n["path"] == path and n["target"].rstrip("/") == "/collections/" + it["keep"]]
    ok += 1 if good else 0
    print("%-32s %s  %s" % (it["retire"], "OK" if good else "MISMATCH",
                            (good[0]["path"] + " -> " + good[0]["target"]) if good else json.dumps(nodes)[:80]))
print("\nredirects verified: %d/%d" % (ok, len(applied)))

# live retry, one shot, browser-like headers
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
time.sleep(3)
it = applied[0]
try:
    req = urllib.request.Request("https://reewii.com" + "/collections/" + it["retire"],
                                 headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
                                          "Accept": "text/html,application/xhtml+xml"})
    r = urllib.request.urlopen(req, timeout=25, context=ctx)
    print("live: %s %s final=%s" % (r.status, it["retire"], r.geturl()))
except urllib.error.HTTPError as e:
    print("live: %s %s -> %s" % (e.code, it["retire"], e.headers.get("Location")))
except Exception as e:
    print("live check unavailable:", str(e)[:80])
