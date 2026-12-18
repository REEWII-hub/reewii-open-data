import json, os, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN = open(os.path.join(ROOT, ".netlify_token"), encoding="utf-8").read().strip()
SITE_ID = "cf5d2370-cb88-485e-8b56-a1afb5c48dc9"
proxy = "http://127.0.0.1:7890"
API = "https://api.netlify.com/api/v1"

def req(method, path, data=None):
    body = json.dumps(data).encode() if data is not None else None
    r = urllib.request.Request(API + path, data=body, method=method)
    r.add_header("Authorization", "Bearer " + TOKEN)
    r.add_header("Content-Type", "application/json")
    op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    try:
        with op.open(r, timeout=60) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:400]

st, s = req("GET", f"/sites/{SITE_ID}")
if isinstance(s, dict):
    keys = ["name", "url", "ssl_url", "password", "sso_login", "sso_login_context",
            "published_deploy", "account_name", "custom_domain", "domain_aliases"]
    print("STATUS", st)
    for k in keys:
        print(f"  {k} = {json.dumps(s.get(k), ensure_ascii=False)[:200]}")
    print("  public_repo =", s.get("published_deploy", {}).get("deploy_ssl_url") if isinstance(s.get("published_deploy"), dict) else None)
else:
    print(st, s)
