# -*- coding: utf-8 -*-
"""Check whether Kaggle's legacy v1 write endpoints still accept this API key."""
import base64, io, json, os, urllib.request, urllib.error

CFG = os.path.join(os.environ["USERPROFILE"], ".kaggle-reewiishop", "kaggle.json")
c = json.load(io.open(CFG, encoding="utf-8"))
auth = base64.b64encode(("%s:%s" % (c["username"], c["key"])).encode()).decode()
proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
op.addheaders = [("Authorization", "Basic " + auth), ("User-Agent", "reewii-agent")]

tests = [
    ("GET", "https://www.kaggle.com/api/v1/datasets/metadata/reewiishop/reewii-open-data", None),
    ("POST", "https://www.kaggle.com/api/v1/datasets/create/version/reewiishop/reewii-open-data", b"{}"),
]
for method, url, data in tests:
    try:
        req = urllib.request.Request(url, data=data, method=method,
                                     headers={"Content-Type": "application/json"} if data else {})
        r = op.open(req, timeout=45)
        print(method, url.split("/api")[1][:60], "->", r.status, r.read()[:200])
    except urllib.error.HTTPError as e:
        print(method, url.split("/api")[1][:60], "->", e.code, e.read()[:300])
    except Exception as e:
        print(method, url, "FAIL", type(e).__name__, e)
