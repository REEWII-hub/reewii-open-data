# -*- coding: utf-8 -*-
"""Verify the collection SEO backfill landed, and try REST for the one legacy-incompatible collection."""
import http.client, io, json, re, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP_RAW = env["SHOPIFY_SHOP"]
SHOP = SHOP_RAW.replace(".myshopify.com", "") + ".myshopify.com"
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
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H,
              body=json.dumps({"query": q, "variables": v}))
    return json.loads(C.getresponse().read().decode())


plan = json.loads(io.open(ROOT + r"\reewii-open-data\dist\seo_backfill_plan.json", encoding="utf-8").read())
targets = plan["collections"]
print("planned:", len(targets))

Q = """query($ids:[ID!]!){ nodes(ids:$ids){ ... on Collection { handle seo{title description} } } }"""
ids = [t["id"] for t in targets]
done = 0
for i in range(0, len(ids), 40):
    r = gql(Q, {"ids": ids[i:i + 40]})
    for nd in r["data"]["nodes"]:
        if not nd:
            continue
        if (nd["seo"]["title"] or "").strip() or (nd["seo"]["description"] or "").strip():
            done += 1
print("collections with seo content now:", done, "/", len(targets))

# ---------- the legacy-incompatible one via REST ----------
r = gql('query($h:String!){collectionByHandle(handle:$h){id handle seo{title description}}}', {"h": "bedroom-furniture"})
c = r["data"]["collectionByHandle"]
print("bedroom-furniture:", c["seo"])
num_id = c["id"].split("/")[-1]

C.request("GET", "/admin/api/%s/smart_collections/%s.json" % (API, num_id), headers=H)
resp = C.getresponse(); raw = resp.read().decode()
print("REST GET", resp.status, raw[:200])
try:
    sc = json.loads(raw).get("smart_collection", {})
except Exception:
    sc = {}
print("  rest seo fields:", sc.get("metafields_global_title_tag"), "|", sc.get("metafields_global_description_tag"))
