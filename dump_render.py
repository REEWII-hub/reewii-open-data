import json, urllib.request, urllib.parse, re
ENV={}
for line in open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line=line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k,v=line.split("=",1); ENV[k.strip()]=v.strip().strip('"').strip("'")
proxy="http://127.0.0.1:7890"
op=urllib.request.build_opener(urllib.request.ProxyHandler({"http":proxy,"https":proxy}))
def req(m,u,p=None,h=None,form=False):
    d,hd=None,dict(h or {})
    if p is not None:
        d=urllib.parse.urlencode(p).encode() if form else json.dumps(p).encode()
        hd["Content-Type"]="application/x-www-form-urlencoded" if form else "application/json"
    r=urllib.request.Request(u,data=d,method=m,headers=hd)
    with op.open(r,timeout=60) as resp: return resp.status, resp.read().decode()
SHOP=ENV["SHOPIFY_SHOP"]; VER=ENV["SHOPIFY_API_VERSION"]; TID=ENV["SHOPIFY_THEME_ID"].split("/")[-1]
st,b=req("POST",f"https://{SHOP}/admin/oauth/access_token",{"client_id":ENV["SHOPIFY_CLIENT_ID"],"client_secret":ENV["SHOPIFY_CLIENT_SECRET"],"grant_type":"client_credentials"},form=True)
H={"X-Shopify-Access-Token":json.loads(b)["access_token"]}
k="sections/header.liquid"
st,b=req("GET",f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json?asset[key]="+urllib.parse.quote(k),h=H)
v=json.loads(b)["asset"]["value"]
for m in re.finditer(r"rw-org-sameas", v):
    s=max(0,m.start()-700); print("=== at",m.start()); print(v[s:m.end()+300].replace("\n"," ")[:1200]); print()
