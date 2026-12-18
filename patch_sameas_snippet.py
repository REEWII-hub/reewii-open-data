import json, urllib.request, urllib.parse, os, time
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
k="snippets/rw-org-sameas.liquid"
st,b=req("GET",f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json?asset[key]="+urllib.parse.quote(k),h=H)
v=json.loads(b)["asset"]["value"]
os.makedirs("dist/shopify-backup", exist_ok=True)
open("dist/shopify-backup/rw-org-sameas.liquid.bak","w",encoding="utf-8",newline="").write(v)
if ".readthedocs.io" in v:
    print("already patched")
else:
    old="rw_v contains '.onrender.com'"
    new="rw_v contains '.onrender.com' or rw_v contains '.readthedocs.io'"
    assert old in v, "anchor not found"
    v2=v.replace(old,new,1)
    payload=json.dumps({"asset":{"key":k,"value":v2}}).encode()
    r=urllib.request.Request(f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json",data=payload,method="PUT",headers={**H,"Content-Type":"application/json"})
    with op.open(r,timeout=60) as resp: print("put",resp.status)
    print("patched, bytes", len(v2.encode()))
