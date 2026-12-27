# -*- coding: utf-8 -*-
"""1) 301 + delete the four style-root aliases (their hubs are far richer).
2) Add a reversible noindex hook to theme.liquid and flag the remaining thin collections."""
import http.client, io, json, ssl, sys, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
APPLY = "--apply" in sys.argv
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("GQLERR", json.dumps(d["errors"])[:300])
    return d.get("data") or {}


PAIRS = [("japandi", "japandi-home-furniture"),
         ("boho-furniture", "boho-home-furniture"),
         ("contemporary", "contemporary-home-furniture"),
         ("mid-century-modern", "mid-century-modern-home-furniture")]

GBH = "query($h:String!){ collectionByHandle(handle:$h){ id productsCount{count} } }"
for drop, keep in PAIRS:
    a = gql(GBH, {"h": drop}).get("collectionByHandle") or {}
    k = gql(GBH, {"h": keep}).get("collectionByHandle") or {}
    print("%-24s n=%-3s -> %-34s n=%s" % (drop, (a.get("productsCount") or {}).get("count"),
                                          keep, (k.get("productsCount") or {}).get("count")))
    if not APPLY or not a:
        continue
    C.request("POST", "/admin/api/%s/redirects.json" % API,
              body=json.dumps({"redirect": {"path": "/collections/" + drop,
                                            "target": "/collections/" + keep}}).encode(), headers=H)
    r = C.getresponse(); print("   redirect:", r.status, r.read().decode()[:90])
    d = gql("""mutation($id:ID!){ collectionDelete(input:{id:$id}){ deletedCollectionId
      userErrors{ field message } } }""", {"id": a["id"]})
    print("   delete:", (d.get("collectionDelete") or {}).get("deletedCollectionId")
          or json.dumps((d.get("collectionDelete") or {}).get("userErrors"))[:120])
    time.sleep(1)

# ---- theme hook for noindex
KEY = "layout/theme.liquid"
C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, KEY), headers=H)
v = json.loads(C.getresponse().read().decode())["asset"]["value"]
MARK = "rw-noindex-thin-collection"
if MARK not in v:
    anchor = """  {%- if template.name == 'blog' and current_tags -%}
  <meta name="robots" content="noindex,follow">
  {%- endif -%}"""
    add = anchor + """

  {%- comment -%} {{MARK}}: 薄集合/重复集合按 metafield 关索引，删 metafield 即恢复 {%- endcomment -%}
  {%- if template.name == 'collection' and collection.metafields.custom.seo_noindex.value == true -%}
  <meta name="robots" content="noindex,follow">
  {%- endif -%}""".replace("{{MARK}}", MARK)
    if anchor not in v:
        print("ANCHOR NOT FOUND - abort hook")
    else:
        v = v.replace(anchor, add, 1)
        print("hook inserted, new size", len(v))
        if APPLY:
            C.request("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME),
                      body=json.dumps({"asset": {"key": KEY, "value": v}}).encode(), headers=H)
            r = C.getresponse(); r.read(); print("   theme put:", r.status)
else:
    print("hook already present")

# ---- metafields on remaining thin collections
cands = json.load(io.open(ROOT + r"\reewii-open-data\dist\noindex-candidates.json", encoding="utf-8"))
skip = {d for d, _ in PAIRS}
targets = [(h, n) for h, n in cands if h not in skip]
print("\nnoindex targets:", len(targets))
if APPLY and targets:
    ids = []
    for h, n in targets:
        c = gql(GBH, {"h": h}).get("collectionByHandle") or {}
        if c:
            ids.append({"ownerId": c["id"]})
    M = """mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){
      userErrors{ field message } } }"""
    mfs = []
    for it in ids:
        mfs.append({"ownerId": it["ownerId"], "namespace": "custom", "key": "seo_noindex",
                    "type": "boolean", "value": "true"})
    for i in range(0, len(mfs), 25):
        d = gql(M, {"m": mfs[i:i + 25]})
        err = (d.get("metafieldsSet") or {}).get("userErrors") or []
        print("   batch", i // 25, "errors:", json.dumps(err)[:160] if err else "none")
