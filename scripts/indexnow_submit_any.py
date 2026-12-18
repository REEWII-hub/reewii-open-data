import json, os, sys, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = open(os.path.join(ROOT, ".indexnow_key"), encoding="utf-8").read().strip()
host = sys.argv[1] if len(sys.argv) > 1 else "reewii-open-data-explorer.vercel.app"
extra = sys.argv[2:]
payload = {
    "host": host,
    "key": KEY,
    "keyLocation": f"https://{host}/{KEY}.txt",
    "urlList": [f"https://{host}/"] + extra,
}
proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))

try:
    r = urllib.request.Request(payload["keyLocation"], headers={"User-Agent": "Mozilla/5.0"})
    with op.open(r, timeout=45) as resp:
        body = resp.read().decode().strip()
    print("keyfile:", resp.status, repr(body), "match:", body == KEY)
except Exception as e:
    print("keyfile ERR:", e)

for endpoint in ("https://api.indexnow.org/indexnow", "https://www.bing.com/indexnow"):
    req = urllib.request.Request(endpoint, data=json.dumps(payload).encode(),
                                headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with op.open(req, timeout=60) as resp:
            print(endpoint, "->", resp.status, resp.read().decode()[:200])
    except urllib.error.HTTPError as e:
        print(endpoint, "-> HTTP", e.code, e.read().decode()[:200])
    except Exception as e:
        print(endpoint, "-> ERR", type(e).__name__, e)
