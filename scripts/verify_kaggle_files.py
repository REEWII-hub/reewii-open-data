# -*- coding: utf-8 -*-
import base64, io, json, os, urllib.request, urllib.error

CFG = os.path.join(os.environ["USERPROFILE"], ".kaggle-reewiishop", "kaggle.json")
c = json.load(io.open(CFG, encoding="utf-8"))
auth = base64.b64encode(("%s:%s" % (c["username"], c["key"])).encode()).decode()
op = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
H = {"Authorization": "Basic " + auth, "User-Agent": "reewii-agent"}

for path in ("view/reewiishop/reewii-open-data", "list?user=reewiishop&page=1"):
    u = "https://www.kaggle.com/api/v1/datasets/" + path
    try:
        d = json.loads(op.open(urllib.request.Request(u, headers=H), timeout=60).read().decode())
    except urllib.error.HTTPError as e:
        print(path, "HTTP", e.code, e.read()[:200].decode("utf-8", "replace"))
        continue
    items = d if isinstance(d, list) else [d]
    for it in items:
        if isinstance(it, dict) and "reewii-open-data" in json.dumps(it)[:4000]:
            print(path)
            for k in ("ref", "title", "lastUpdated", "versionNumber", "totalBytes", "downloadCount", "viewCount", "subtitle"):
                if k in it:
                    print("  ", k, "=", str(it[k])[:90])
            files = it.get("files") or it.get("datasetFiles") or []
            print("   files:", len(files))
            break
