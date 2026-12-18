import base64, json, os, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
creds = {}
for line in open(os.path.join(ROOT, ".gh_cred.txt"), encoding="utf-8").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        creds[k.strip()] = v.strip()
TOKEN = creds["password"]
REPO = "REEWII-hub/reewii-open-data"
KEY = open(os.path.join(ROOT, ".indexnow_key"), encoding="utf-8").read().strip()
proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))


def gh(method, path, payload=None):
    url = "https://api.github.com" + path
    data = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(url, data=data, method=method)
    r.add_header("Authorization", "Bearer " + TOKEN)
    r.add_header("Accept", "application/vnd.github+json")
    r.add_header("Content-Type", "application/json")
    r.add_header("User-Agent", "reewii-agent")
    try:
        with op.open(r, timeout=90) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]


path = f"/repos/{REPO}/contents/docs/{KEY}.txt"
st, cur = gh("GET", path)
payload = {
    "message": "chore: add IndexNow key file",
    "content": base64.b64encode(KEY.encode()).decode(),
}
if st == 200:
    payload["sha"] = cur["sha"]
    print("existing sha:", cur["sha"])
st, res = gh("PUT", path, payload)
print("put:", st, (res.get("commit", {}).get("sha") if isinstance(res, dict) else res))
