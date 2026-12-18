import json, os, io, time, zipfile, base64, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN = "nfp_4i7JLiYtu3Zb5rfHXkSMoaBnGM65c9ix3cbd"
open(os.path.join(ROOT, ".netlify_token"), "w", encoding="utf-8").write(TOKEN)
SRC = os.path.join(ROOT, "dist", "hf-space")
proxy = "http://127.0.0.1:7890"
API = "https://api.netlify.com/api/v1"

def req(method, path, data=None, ctype="application/json", tries=3):
    url = path if path.startswith("http") else API + path
    body = json.dumps(data).encode() if (data is not None and ctype == "application/json") else data
    for a in range(tries):
        r = urllib.request.Request(url, data=body, method=method)
        r.add_header("Authorization", "Bearer " + TOKEN)
        r.add_header("Content-Type", ctype)
        r.add_header("User-Agent", "reewii-agent")
        op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
        try:
            with op.open(r, timeout=90) as resp:
                txt = resp.read().decode()
                return resp.status, (json.loads(txt) if txt.strip().startswith(("{", "[")) else txt)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()[:400]
        except Exception as e:
            if a == tries - 1:
                return 0, f"{type(e).__name__}: {e}"
            time.sleep(2)

# 1. create site
st, site = req("POST", "/sites", {"name": "reewii-open-data-explorer"})
if st not in (200, 201):
    print("site create failed:", st, site)
    st, sites = req("GET", "/sites")
    print("existing sites:", [(s.get("name"), s.get("url")) for s in sites][:5] if isinstance(sites, list) else sites)
    raise SystemExit(1)
SITE_ID = site["id"]
print("site:", site.get("name"), site.get("url"), "id:", SITE_ID)

# 2. zip the static site
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for dirpath, _, names in os.walk(SRC):
        for n in names:
            p = os.path.join(dirpath, n)
            rel = os.path.relpath(p, SRC).replace("\\", "/")
            z.write(p, rel)
payload = buf.getvalue()
print("zip bytes:", len(payload))

# 3. deploy
st, dep = req("POST", f"/sites/{SITE_ID}/deploys", payload, ctype="application/zip")
if st not in (200, 201):
    print("deploy failed:", st, dep)
    raise SystemExit(1)
print("deploy:", dep.get("id"), dep.get("state"), dep.get("deploy_ssl_url") or dep.get("ssl_url"))

DEP = dep["id"]
for i in range(20):
    time.sleep(4)
    st, cur = req("GET", f"/deploys/{DEP}")
    state = cur.get("state") if isinstance(cur, dict) else "?"
    print("  poll", i, state)
    if state in ("ready", "error"):
        print("final:", state, cur.get("ssl_url"))
        print("admin:", cur.get("admin_url"))
        break
