import json, os, io, time, zipfile, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN = open(os.path.join(ROOT, ".netlify_token"), encoding="utf-8").read().strip()
SITE_ID = "cf5d2370-cb88-485e-8b56-a1afb5c48dc9"
SRC = os.path.join(ROOT, "dist", "hf-space")
proxy = "http://127.0.0.1:7890"
API = "https://api.netlify.com/api/v1"


def req(method, path, data=None, ctype="application/json"):
    url = API + path
    body = json.dumps(data).encode() if (data is not None and ctype == "application/json") else data
    r = urllib.request.Request(url, data=body, method=method)
    r.add_header("Authorization", "Bearer " + TOKEN)
    r.add_header("Content-Type", ctype)
    op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    try:
        with op.open(r, timeout=120) as resp:
            txt = resp.read().decode()
            return resp.status, json.loads(txt) if txt.strip().startswith(("{", "[")) else txt
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:400]


buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for dirpath, _, names in os.walk(SRC):
        for n in names:
            p = os.path.join(dirpath, n)
            z.write(p, os.path.relpath(p, SRC).replace("\\", "/"))
payload = buf.getvalue()
print("zip bytes:", len(payload))

st, dep = req("POST", f"/sites/{SITE_ID}/deploys", payload, ctype="application/zip")
print("deploy:", st, dep.get("id") if isinstance(dep, dict) else dep)
if st not in (200, 201):
    raise SystemExit(1)
DEP = dep["id"]
for i in range(20):
    time.sleep(4)
    st, cur = req("GET", f"/deploys/{DEP}")
    state = cur.get("state") if isinstance(cur, dict) else "?"
    if state in ("ready", "error"):
        print("final:", state, cur.get("ssl_url"))
        break
print("site:", req("GET", f"/sites/{SITE_ID}")[1].get("ssl_url"))
