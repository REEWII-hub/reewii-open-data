import json, os, urllib.request, urllib.error, time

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

st, s = req("PATCH", f"/sites/{SITE_ID}", {"sso_login": False, "sso_login_context": "some"})
print("PATCH", st)
if isinstance(s, dict):
    print("  sso_login =", s.get("sso_login"), "context =", s.get("sso_login_context"), "password =", s.get("password"))
else:
    print(" ", s)

time.sleep(3)
try:
    r = urllib.request.Request("https://reewii-open-data-explorer.netlify.app/", headers={"User-Agent": "Mozilla/5.0"})
    op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    with op.open(r, timeout=60) as resp:
        h = resp.read().decode("utf-8", "replace")
        print("GET /", resp.status, len(h), "bytes")
        print("  reewii.com links:", h.count("https://reewii.com"))
        print("  jsonld blocks:", h.count('application/ld+json'))
        import re
        m = re.search(r"<title>(.*?)</title>", h, re.S)
        print("  title:", m.group(1) if m else None)
except urllib.error.HTTPError as e:
    print("GET / HTTPError", e.code)
