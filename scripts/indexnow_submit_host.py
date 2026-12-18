import json, os, sys, time, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = open(os.path.join(ROOT, ".indexnow_key"), encoding="utf-8").read().strip()
proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))

hosts = sys.argv[1:] or ["reewii-hub.github.io"]
for host in hosts:
    prefix = "/reewii-open-data" if host.endswith("github.io") else ""
    kl = f"https://{host}{prefix}/{KEY}.txt"
    ok = False
    for i in range(8):
        try:
            r = urllib.request.Request(kl, headers={"User-Agent": "Mozilla/5.0"})
            with op.open(r, timeout=45) as resp:
                body = resp.read().decode().strip()
            print(f"{host} keyfile {resp.status} match={body == KEY}")
            ok = body == KEY
            if ok:
                break
        except Exception as e:
            print(f"{host} keyfile try{i+1}: {type(e).__name__}")
        time.sleep(15)
    if not ok:
        print(host, "keyfile not ready, skip")
        continue
    payload = {"host": host, "key": KEY, "keyLocation": kl, "urlList": [f"https://{host}/reewii-open-data/"]}
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with op.open(req, timeout=60) as resp:
            print(host, "indexnow ->", resp.status)
    except urllib.error.HTTPError as e:
        print(host, "indexnow -> HTTP", e.code, e.read().decode()[:200])
