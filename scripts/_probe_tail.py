import json,ssl,urllib.parse,urllib.request
ENV=r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
def le(p):
    d={}
    for line in open(p,encoding="utf-8-sig"):
        line=line.strip()
        if line and not line.startswith("#") and "=" in line:
            k,v=line.split("=",1); d[k.strip()]=v.strip()
    return d
e=le(ENV); shop=e["SHOPIFY_SHOP"]; ver=e["SHOPIFY_API_VERSION"]; tid="192958988582"
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
OP=urllib.request.build_opener(urllib.request.ProxyHandler({"http":"http://127.0.0.1:7890","https":"http://127.0.0.1:7890"}),urllib.request.HTTPSHandler(context=ctx))
b=urllib.parse.urlencode({"grant_type":"client_credentials","client_id":e["SHOPIFY_CLIENT_ID"],"client_secret":e["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK=json.loads(OP.open(urllib.request.Request("https://%s/admin/oauth/access_token"%shop,data=b,headers={"Content-Type":"application/x-www-form-urlencoded"}),timeout=60).read())["access_token"]
u="https://%s/admin/api/%s/themes/%s/assets.json?asset[key]=layout/theme.liquid"%(shop,ver,tid)
src=json.loads(OP.open(urllib.request.Request(u,headers={"X-Shopify-Access-Token":TOK}),timeout=90).read())["asset"]["value"]
lines=src.split("\n")
print("total lines:",len(lines))
for i,l in enumerate(lines):
    if "footer" in l.lower() or "</body>" in l or "sections" in l.lower():
        print(i+1, l[:140])
