import json, os, base64, urllib.request, urllib.error
ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
f = dict(l.split("=",1) for l in open(os.path.join(ROOT,".gh_cred.txt"),encoding="utf-8-sig").read().splitlines() if "=" in l)
U,T = f["username"].strip(), f["password"].strip()
proxy="http://127.0.0.1:7890"
def call(m,p):
    req=urllib.request.Request("https://api.github.com"+p, method=m)
    req.add_header("Authorization","Basic "+base64.b64encode(f"{U}:{T}".encode()).decode())
    req.add_header("Accept","application/vnd.github+json"); req.add_header("User-Agent","reewii-agent")
    op=urllib.request.build_opener(urllib.request.ProxyHandler({"http":proxy,"https":proxy}))
    try:
        with op.open(req,timeout=40) as r: return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e: return e.code, e.read().decode()[:200]
st,b=call("GET","/repos/REEWII-hub/reewii-open-data/pages")
print("pages:",st, (b.get("status"), b.get("html_url"), b.get("source")) if st==200 else b)
st,b=call("GET","/repos/REEWII-hub/reewii-open-data/pages/builds/latest")
print("build:",st, (b.get("status"), b.get("error",{}).get("message"), b.get("created_at")) if st==200 else b)
