import json, os, urllib.request, urllib.error, time, re
ROOT = os.getcwd()
TOKEN = open(".netlify_token", encoding="utf-8").read().strip()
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
for payload in ({"sso_login": False}, {"sso_login_context": "none"}, {"visitor_access": "public"}):
    st, s = req("PATCH", f"/sites/{SITE_ID}", payload)
    print(payload, "->", st, (s if not isinstance(s, dict) else {k: s.get(k) for k in ("sso_login","sso_login_context","visitor_access","password")}))
    if st in (200, 201):
        break
time.sleep(3)
try:
    r = urllib.request.Request("https://reewii-open-data-explorer.netlify.app/", headers={"User-Agent": "Mozilla/5.0"})
    op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    with op.open(r, timeout=60) as resp:
        h = resp.read().decode("utf-8", "replace")
        print("GET /", resp.status, len(h), "bytes; reewii.com links:", h.count("https://reewii.com"), "jsonld:", h.count("application/ld+json"))
        m = re.search(r"<title>(.*?)</title>", h, re.S); print("title:", m.group(1) if m else None)
except urllib.error.HTTPError as e:
    print("GET / HTTPError", e.code)
