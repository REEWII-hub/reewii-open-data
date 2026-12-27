# -*- coding: utf-8 -*-
"""Put llms.txt into REEWII-hub/reewii-open-data at docs/ (GitHub Pages root)
and at repo root (in case another host publishes from root)."""
import base64, json, os, sys, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raw = open(os.path.join(ROOT, ".gh_cred.txt"), encoding="utf-8-sig").read()
f = dict(l.split("=", 1) for l in raw.splitlines() if "=" in l)
USER, TOKEN = f["username"].strip(), f["password"].strip()
REPO = "REEWII-hub/reewii-open-data"
OPENER = urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"})
)


def call(method, path, payload=None):
    url = "https://api.github.com" + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Basic " + base64.b64encode(("%s:%s" % (USER, TOKEN)).encode()).decode())
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "reewii-agent")
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with OPENER.open(req, timeout=60) as r:
            body = r.read().decode()
            return r.status, (json.loads(body) if body.strip() else {})
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:400]


txt = open(os.path.join(ROOT, "dist", "mirrors", "ghpages", "llms.txt"), "rb").read()
content = base64.b64encode(txt).decode()

for path in ("docs/llms.txt", "llms.txt"):
    st, cur = call("GET", "/repos/%s/contents/%s" % (REPO, path))
    payload = {"message": "docs: add llms.txt for LLM/answer-engine discovery", "content": content}
    if st == 200 and isinstance(cur, dict):
        payload["sha"] = cur["sha"]
        print("existing", path, "sha", cur["sha"][:8])
    elif st != 404:
        print("WARN get", path, st, cur)
    st2, res = call("PUT", "/repos/%s/contents/%s" % (REPO, path), payload)
    print(path, "->", st2, (res.get("commit", {}) or {}).get("sha", "")[:8] if isinstance(res, dict) else str(res)[:200])
