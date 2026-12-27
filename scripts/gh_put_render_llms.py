# -*- coding: utf-8 -*-
"""Render publishes from /render-site (Publish Directory). Put llms.txt there
so https://reewii-open-data.onrender.com/llms.txt stops 404ing."""
import base64, json, os, urllib.error, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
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


pairs = [("render-site/llms.txt", "dist/mirrors/render/llms.txt")]
for dst, src in pairs:
    txt = open(os.path.join(ROOT, *src.split("/")), "rb").read()
    st, cur = call("GET", "/repos/%s/contents/%s" % (REPO, dst))
    payload = {"message": "render: add llms.txt so /llms.txt serves 200", "content": base64.b64encode(txt).decode()}
    if st == 200 and isinstance(cur, dict):
        payload["sha"] = cur["sha"]
        print("existing", dst, cur["sha"][:8])
    elif st != 404:
        print("WARN get", dst, st, cur)
    st2, res = call("PUT", "/repos/%s/contents/%s" % (REPO, dst), payload)
    print(dst, "->", st2, (res.get("commit", {}) or {}).get("sha", "")[:8] if isinstance(res, dict) else str(res)[:200])
