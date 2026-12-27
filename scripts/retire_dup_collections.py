# -*- coding: utf-8 -*-
"""Retire 5 verified duplicate collections via 301 (reversible; no publish scope needed).

Note: write_publications is not in the app scope, so collections cannot be unpublished
through the API. A URL redirect on the collection path is checked before the route,
so the old URL resolves 301 -> keep side. Deleting the redirect fully restores it.
"""
import io, json, ssl, time, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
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


PLAN = [
 {"retire": "bathroom-storage",             "keep": "bath-and-laundry-bathroom-storage", "why": "66/66 identical; keep side has 930-char body"},
 {"retire": "bath-accessories-cat2",        "keep": "lighting-bulbs-and-accessories",    "why": "55/55 identical; contents are light accessories, not bath"},
 {"retire": "office-storage-light",         "keep": "holiday-light-storage",             "why": "56/57 = 98%; keep side larger (76 items)"},
 {"retire": "fall-gift-basket",             "keep": "fall-gifts",                        "why": "20/20 identical; broader head term"},
 {"retire": "fall-dish-cloths-dish-towels", "keep": "fall-kitchen-textiles",             "why": "11/11 identical; keep side SEO title already says dish towels"},
]
REDIR_CREATE = """mutation($r:UrlRedirectInput!){ urlRedirectCreate(urlRedirect:$r){
 urlRedirect{ id path target } userErrors{ field message } } }"""
CQ = 'query($h:String!){ collectionByHandle(handle:$h){ id handle title } }'

applied = []
for it in PLAN:
    keep = gql(CQ, {"h": it["keep"]})["data"]["collectionByHandle"]
    if not keep:
        print("SKIP: keep side missing", it["keep"]); continue
    path, target = "/collections/" + it["retire"], "/collections/" + it["keep"]
    r = gql(REDIR_CREATE, {"r": {"path": path, "target": target}})
    ue = r["data"]["urlRedirectCreate"]["userErrors"]
    if ue:
        msg = json.dumps(ue)[:150]
        status = "exists" if ("taken" in msg.lower() or "already" in msg.lower()) else "FAIL"
        print("%-32s %s  %s" % (it["retire"], status, msg))
        it["redirect"] = status
    else:
        red = r["data"]["urlRedirectCreate"]["urlRedirect"]
        print("%-32s created  %s -> %s" % (it["retire"], red["path"], red["target"]))
        it["redirect"] = "created"
        it["redirect_id"] = red["id"]
    applied.append(it)
    time.sleep(0.3)

io.open(BASE + r"\dist\dup_collection_301_applied.json", "w", encoding="utf-8").write(
    json.dumps(applied, ensure_ascii=False, indent=1))

# live check
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
print("\nlive check (https://reewii.com/collections/<retired>):")
for it in applied:
    url = "https://reewii.com/collections/" + it["retire"]
    try:
        req = urllib.request.Request(url, method="GET", headers={"User-Agent": "Mozilla/5.0"})
        resp = urllib.request.urlopen(req, timeout=25, context=ctx)
        print("  %-32s %s  final=%s" % (it["retire"], resp.status, resp.geturl()[:70]))
    except urllib.error.HTTPError as e:
        loc = e.headers.get("Location", "")
        print("  %-32s %s -> %s" % (it["retire"], e.code, loc[:70]))
    except Exception as e:
        print("  %-32s check failed: %s" % (it["retire"], str(e)[:60]))
