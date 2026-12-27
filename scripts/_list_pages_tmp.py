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
    r=json.loads(urllib.request.urlopen(urllib.request.Request("https://%s/admin/api/%s/graphql.json"%(SHOP,VER),data=json.dumps({"query":q}).encode(),headers={"X-Shopify-Access-Token":TOK,"Content-Type":"application/json"}),timeout=90).read())
    if "errors" in r: raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]
cur=None; hs=[]
while True:
    after=', after: "%s"'%cur if cur else ""
    d=gql('{ pages(first: 250%s) { pageInfo { hasNextPage endCursor } nodes { handle } } }'%after)["pages"]
    hs += [n["handle"] for n in d["nodes"]]
    if not d["pageInfo"]["hasNextPage"]: break
    cur=d["pageInfo"]["endCursor"]
print(len(hs))
for h in sorted(hs): print(h)
