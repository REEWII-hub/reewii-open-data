# -*- coding: utf-8 -*-
"""Inspect how style collections are built (rules vs manual), sample tags, and check
the nightstand pair that looked duplicated."""
import http.client, io, json, ssl, collections

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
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
        print("GQLERR", json.dumps(d["errors"])[:260])
    return d.get("data") or {}


Q = """query($h:String!){ collectionByHandle(handle:$h){ title productsCount{count}
  ruleSet{ appliedDisjunctively rules{ column relation condition } }
  products(first:6){ nodes{ title tags } } } }"""
for h in ["boho-home-furniture", "japandi-home-furniture", "japandi-nightstands",
          "boho-nightstands", "nightstands", "rustic", "japandi"]:
    cb = gql(Q, {"h": h}).get("collectionByHandle")
    if not cb:
        print(h, "-> not found\n"); continue
    rs = cb.get("ruleSet") or {}
    rules = " | ".join("%s %s %s" % (r["column"], r["relation"], r["condition"])
                       for r in (rs.get("rules") or [])) or "(manual / no rules)"
    print("%-26s n=%-4d rules: %s" % (h, cb["productsCount"]["count"], rules))
    for p in cb["products"]["nodes"][:3]:
        print("    -", p["title"][:58], "| tags:", (p["tags"] or [])[:8])
    print()

# overlap of the nightstand pair
def ids(h):
    out, cur = {}, None
    q = """query($h:String!,$c:String){ collectionByHandle(handle:$h){
      products(first:250, after:$c){ pageInfo{hasNextPage endCursor} nodes{ id title } } } }"""
    while True:
        cb = gql(q, {"h": h, "c": cur}).get("collectionByHandle")
        if not cb:
            break
        for p in cb["products"]["nodes"]:
            out[p["id"]] = p["title"]
        if not cb["products"]["pageInfo"]["hasNextPage"]:
            break
        cur = cb["products"]["pageInfo"]["endCursor"]
    return out


a, b2 = ids("boho-nightstands"), ids("japandi-nightstands")
inter = set(a) & set(b2)
print("boho-nightstands=%d japandi-nightstands=%d overlap=%d jaccard=%.3f"
      % (len(a), len(b2), len(inter), len(inter) / max(1, len(set(a) | set(b2)))))
for pid in list(inter)[:6]:
    print("   dup:", a[pid][:70])
