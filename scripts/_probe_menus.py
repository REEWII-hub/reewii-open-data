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
b=urllib.parse.urlencode({"grant_type":"client_credentials","client_id":e["SHOPIFY_CLIENT_ID"],"client_secret":e["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK=json.loads(OP.open(urllib.request.Request("https://%s/admin/oauth/access_token"%shop,data=b,headers={"Content-Type":"application/x-www-form-urlencoded"}),timeout=60).read())["access_token"]
def g(path):
    u="https://%s/admin/api/%s/%s"%(shop,ver,path)
    r=urllib.request.Request(u,headers={"X-Shopify-Access-Token":TOK})
    return json.loads(OP.open(r,timeout=90).read().decode())
try:
    d=g("menus.json?limit=50")
    for m in d.get("menus",[]):
        print("MENU", m["id"], m["handle"], "| items:", len(m["items"]))
        for it in m["items"][:40]:
            print("   -", it.get("title"), "->", it.get("url"))
except Exception as ex:
    print("menus ERR", ex)
