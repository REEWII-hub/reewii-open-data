import json, os, base64, time, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f = dict(l.split("=", 1) for l in open(os.path.join(ROOT, ".gh_cred.txt"), encoding="utf-8-sig").read().splitlines() if "=" in l)
U, T = f["username"].strip(), f["password"].strip()
REPO = "REEWII-hub/reewii-open-data"
proxy = "http://127.0.0.1:7890"
SRC = os.path.join(ROOT, "dist", "hf-space")

def call(method, path, payload=None, tries=4):
    last = None
    for attempt in range(tries):
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request("https://api.github.com" + path, data=data, method=method)
        req.add_header("Authorization", "Basic " + base64.b64encode(f"{U}:{T}".encode()).decode())
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("User-Agent", "reewii-agent")
        if data:
            req.add_header("Content-Type", "application/json")
        op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
        try:
            with op.open(req, timeout=45) as r:
                b = r.read().decode()
                return r.status, (json.loads(b) if b.strip() else {})
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()[:300]
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
            time.sleep(2 + attempt * 2)
    return 0, last

# only the two files that changed; Contents API keeps each request small
for rel, msg in [("index.html", "docs: dataset JSON-LD, canonical to data portal"),
                 ("robots.txt", "docs: allow crawlers")]:
    src = os.path.join(SRC, rel)
    content = open(src, "rb").read()
    target = f"docs/{rel}"
    st, cur = call("GET", f"/repos/{REPO}/contents/{target}")
    sha = cur.get("sha") if st == 200 and isinstance(cur, dict) else None
    payload = {"message": msg, "content": base64.b64encode(content).decode(), "branch": "main"}
    if sha:
        payload["sha"] = sha
    st, r = call("PUT", f"/repos/{REPO}/contents/{target}", payload)
    print(f"{target}: {st}", (r.get("commit", {}).get("sha", "")[:8] or r) if st in (200, 201) else r)
