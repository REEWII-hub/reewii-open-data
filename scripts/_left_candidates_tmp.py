# -*- coding: utf-8 -*-
import io, json, urllib.parse, urllib.request
env={}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l=l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k,v=l.split("=",1); env[k.strip().strip('"').strip("'")]=v.strip().strip('"').strip("'")
SHOP,VER=env["SHOPIFY_SHOP"],env["SHOPIFY_API_VERSION"]
b=urllib.parse.urlencode({"grant_type":"client_credentials","client_id":env["SHOPIFY_CLIENT_ID"],"client_secret":env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK=json.loads(urllib.request.urlopen(urllib.request.Request("https://%s/admin/oauth/access_token"%SHOP,data=b),timeout=40).read())["access_token"]
def gql(q):
    r=json.loads(urllib.request.urlopen(urllib.request.Request("https://%s/admin/api/%s/graphql.json"%(SHOP,VER),data=json.dumps({"query":q}).encode(),headers={"X-Shopify-Access-Token":TOK,"Content-Type":"application/json"}),timeout=120).read())
    if "errors" in r: raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]
rows={}; cur=None
while True:
    after=', after: "%s"'%cur if cur else ""
    d=gql('{ collections(first: 250%s) { pageInfo { hasNextPage endCursor } nodes { handle productsCount { count } metafield(namespace:"custom", key:"answer_block") { value } } } }'%after)["collections"]
    for n in d["nodes"]:
        rows[n["handle"]]=(n["productsCount"]["count"], bool(n["metafield"] and n["metafield"]["value"].strip()))
    if not d["pageInfo"]["hasNextPage"]: break
    cur=d["pageInfo"]["endCursor"]
KW=("bed","sofa","chair","table","desk","shelf","bookcase","cabinet","dresser","nightstand","drawer","drawers","bench","stool","wardrobe","closet","mirror","light","lamp","sconce","rug","curtain","tv","crib","bath","laundry","kitchen","pantry","storage","hall","entry","dining","living","office","home")
cand=[(c,h) for h,(c,has) in rows.items() if not has and c>=20 and any(k in h for k in KW)]
cand.sort(key=lambda x:-x[0])
print("coverable-ish no-block (>20 products):", len(cand))
for c,h in cand[:45]: print("%5d  %s"%(c,h))
