import json, os, base64, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raw = open(os.path.join(ROOT, ".gh_cred.txt"), encoding="utf-8-sig").read()
f = dict(l.split("=", 1) for l in raw.splitlines() if "=" in l)
USER, TOKEN = f["username"].strip(), f["password"].strip()
REPO = "REEWII-hub/reewii-open-data"
proxy = "http://127.0.0.1:7890"
SRC = os.path.join(ROOT, "dist", "hf-space")

def call(method, path, payload=None):
    url = "https://api.github.com" + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Basic " + base64.b64encode(f"{USER}:{TOKEN}".encode()).decode())
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "reewii-agent")
    if data:
        req.add_header("Content-Type", "application/json")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    try:
        with opener.open(req, timeout=60) as r:
            body = r.read().decode()
            return r.status, (json.loads(body) if body.strip() else {})
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]

# 1. current head
st, ref = call("GET", f"/repos/{REPO}/git/ref/heads/main")
if st != 200:
    raise SystemExit(f"ref failed {st} {ref}")
head = ref["object"]["sha"]
st, commit = call("GET", f"/repos/{REPO}/git/commits/{head}")
base_tree = commit["tree"]["sha"]
print("head:", head[:8], "tree:", base_tree[:8])

# 2. blobs
files = []
for dirpath, _, names in os.walk(SRC):
    for n in names:
        p = os.path.join(dirpath, n)
        rel = os.path.relpath(p, SRC).replace("\\", "/")
        files.append((f"docs/{rel}", p))
files.append(("docs/.nojekyll", None))
print("files to push:", len(files))

entries = []
for path, p in files:
    content = b"" if p is None else open(p, "rb").read()
    st, blob = call("POST", f"/repos/{REPO}/git/blobs",
                    {"content": base64.b64encode(content).decode(), "encoding": "base64"})
    if st not in (200, 201):
        raise SystemExit(f"blob failed for {path}: {st} {blob}")
    entries.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
print("blobs uploaded:", len(entries))

# 3. tree + commit
st, tree = call("POST", f"/repos/{REPO}/git/trees",
                {"base_tree": base_tree, "tree": entries})
if st not in (200, 201):
    raise SystemExit(f"tree failed: {st} {tree}")
st, newc = call("POST", f"/repos/{REPO}/git/commits",
                {"message": "docs: add static data explorer for GitHub Pages (24 tables, 275 rows)", 
                 "tree": tree["sha"], "parents": [head]})
if st not in (200, 201):
    raise SystemExit(f"commit failed: {st} {newc}")
st, upd = call("PATCH", f"/repos/{REPO}/git/refs/heads/main", {"sha": newc["sha"]})
print("commit:", newc["sha"][:8], "ref update:", st)

# 4. enable pages
st, body = call("POST", f"/repos/{REPO}/pages",
                {"source": {"branch": "main", "path": "/docs"}})
if st in (200, 201):
    print("pages enabled:", body.get("html_url"), "status:", body.get("status"))
else:
    st2, body2 = call("PUT", f"/repos/{REPO}/pages",
                      {"source": {"branch": "main", "path": "/docs"}})
    print("pages put:", st2, body2 if st2 not in (200, 201, 204) else "ok")
