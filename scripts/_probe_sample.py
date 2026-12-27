import json,ssl,re,urllib.parse,urllib.request
from collections import Counter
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
op=urllib.request.build_opener(urllib.request.ProxyHandler({"http":"http://127.0.0.1:7890","https":"http://127.0.0.1:7890"}),urllib.request.HTTPSHandler(context=ctx))
body=urllib.parse.urlencode({"grant_type":"client_credentials","client_id":e["SHOPIFY_CLIENT_ID"],"client_secret":e["SHOPIFY_CLIENT_SECRET"]}).encode()
tok=json.loads(op.open(urllib.request.Request("https://%s/admin/oauth/access_token"%shop,data=body,headers={"Content-Type":"application/x-www-form-urlencoded"}),timeout=60).read())["access_token"]
def g(path):
    u="https://%s/admin/api/%s/%s"%(shop,ver,path)
    r=op.open(urllib.request.Request(u,headers={"X-Shopify-Access-Token":tok}),timeout=120)
    return json.loads(r.read().decode()), r.headers.get("Link","")
prods=[]; page=""; n=0
while n<5:
    path="products.json?limit=250&fields=id,handle,title,body_html,product_type,vendor,created_at"
    if page: path+="&page_info=%s&limit=250"%page
    data,link=g(path)
    prods.extend(data["products"]); n+=1
    m=re.search(r'page_info=([^>&]+)',link)
    if not m: break
    page=m.group(1)
print("sampled",len(prods))
w=[]
for p in prods:
    t=re.sub(r"<[^>]+>"," ",p.get("body_html") or "")
    w.append(len(re.findall(r"[A-Za-z0-9']+",t)))
w.sort(); k=len(w)
print("desc words: min=%d p25=%d median=%d p75=%d max=%d"%(w[0],w[k//4],w[k//2],w[3*k//4],w[-1]))
print("empty<20:",sum(1 for x in w if x<20),"| <60:",sum(1 for x in w if x<60),"| >=150:",sum(1 for x in w if x>=150))
types=Counter((p.get("product_type") or "(blank)") for p in prods)
print("types:",len(types))
for t,c in types.most_common(10): print("   %-38s %d"%(t[:38],c))
vendors=Counter((p.get("vendor") or "(blank)") for p in prods)
print("vendors:",len(vendors))
for v,c in vendors.most_common(6): print("   %-28s %d"%(v[:28],c))
tt=Counter(p["title"].strip().lower() for p in prods)
print("dup titles in sample:",sum(1 for t,c in tt.items() if c>1))
print("sample titles:")
for p in prods[:6]: print("   -",p["title"][:95])
