import json,ssl,urllib.parse,urllib.request,hashlib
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
def req(method,path,payload=None):
    u="https://%s/admin/api/%s/%s"%(shop,ver,path)
    data=json.dumps(payload).encode() if payload is not None else None
    r=urllib.request.Request(u,data=data,method=method,headers={"X-Shopify-Access-Token":TOK,"Content-Type":"application/json"})
    resp=OP.open(r,timeout=90)
    return json.loads(resp.read().decode())
try:
    a=req("GET","themes/%s/assets.json"%tid)["assets"]
    print("assets:",len(a))
    for x in a:
        if x["key"].startswith(("layout/","sections/footer","sections/announcement")): print("   ",x["key"])
except Exception as ex: print("assets ERR",ex)
try:
    src=req("GET","themes/%s/assets.json?asset[key]=layout/theme.liquid"%tid)["asset"]["value"]
    print("theme.liquid bytes:",len(src.encode()))
    print("has footer section ref:", "footer" in src)
    # no-op write test to check write_themes scope
    res=req("PUT","themes/%s/assets.json"%tid,{"asset":{"key":"layout/theme.liquid","value":src}})
    print("write test OK, updated_at:", res["asset"].get("updated_at"))
except Exception as ex:
    print("write/liquid ERR:", ex)
