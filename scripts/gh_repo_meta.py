import json, os, base64, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raw = open(os.path.join(ROOT, ".gh_cred.txt"), encoding="utf-8-sig").read()
f = dict(l.split("=", 1) for l in raw.splitlines() if "=" in l)
USER, TOKEN = f["username"].strip(), f["password"].strip()
REPO = "REEWII-hub/reewii-open-data"
proxy = "http://127.0.0.1:7890"

def call(method, path, payload=None):
    url = path if path.startswith("http") else "https://api.github.com" + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Basic " + base64.b64encode(f"{USER}:{TOKEN}".encode()).decode())
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "reewii-agent")
    if data:
        req.add_header("Content-Type", "application/json")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    try:
        with opener.open(req, timeout=40) as r:
            body = r.read().decode()
            return r.status, (json.loads(body) if body.strip() else {})
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]

print("== current repo ==")
st, body = call("GET", f"/repos/{REPO}")
if st == 200:
    print("description:", body.get("description"))
    print("homepage   :", body.get("homepage"))
    print("topics     :", body.get("topics"))

print("== pages status ==")
st, body = call("GET", f"/repos/{REPO}/pages")
print(st, body if isinstance(body, str) else {k: body.get(k) for k in ("status", "html_url", "source")})

print("== patch repo metadata ==")
st, body = call("PATCH", f"/repos/{REPO}", {
    "description": "Open furniture dimension and clearance tables for US rooms - 24 tables, 275 rows, CC BY 4.0.",
    "homepage": "https://reewii.com/pages/open-data",
    "topics": ["open-data", "furniture", "interior-design", "dataset", "csv", "accessibility", "home-decor"],
})
print(st, {k: body.get(k) for k in ("homepage", "description", "topics")} if st == 200 else body)
