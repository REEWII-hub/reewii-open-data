import json,ssl,urllib.parse,urllib.request
ENV=r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
def le(p):
    d={}
    for line in open(p,encoding="utf-8-sig"):
        line=line.strip()
        if line and not line.startswith("#") and "=" in line:
            k,v=line.split("=",1); d[k.strip()]=v.strip()
    return d
e=le(ENV); shop=e["SHOPIFY_SHOP"]; ver=e["SHOPIFY_API_VERSION"]
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
OP=urllib.request.build_opener(urllib.request.ProxyHandler({"http":"http://127.0.0.1:7890","https":"http://127.0.0.1:7890"}),urllib.request.HTTPSHandler(context=ctx))
body=urllib.parse.urlencode({"grant_type":"client_credentials","client_id":e["SHOPIFY_CLIENT_ID"],"client_secret":e["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK=json.loads(OP.open(urllib.request.Request("https://%s/admin/oauth/access_token"%shop,data=body,headers={"Content-Type":"application/x-www-form-urlencoded"}),timeout=60).read())["access_token"]
GQL="https://%s/admin/api/%s/graphql.json"%(shop,ver)
def gql(q,v=None):
    payload=json.dumps({"query":q,"variables":v or {}}).encode()
    r=urllib.request.Request(GQL,data=payload,headers={"X-Shopify-Access-Token":TOK,"Content-Type":"application/json"})
    return json.loads(OP.open(r,timeout=120).read().decode())
print(json.dumps(gql("{ shop { name } }"),ensure_ascii=False)[:300])
print(json.dumps(gql("query { currentBulkOperation { id status errorCode objectCount fileSize url } }"),ensure_ascii=False)[:400])
