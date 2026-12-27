# -*- coding: utf-8 -*-
"""Read back the Kaggle dataset metadata and report DOI / version state."""
import base64, io, json, os, sys, urllib.request, urllib.error

CFG = os.path.join(os.environ["USERPROFILE"], ".kaggle-reewiishop", "kaggle.json")
URL = "https://www.kaggle.com/api/v1/datasets/metadata/reewiishop/reewii-open-data"
c = json.load(io.open(CFG, encoding="utf-8"))
auth = base64.b64encode(("%s:%s" % (c["username"], c["key"])).encode()).decode()
op = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
req = urllib.request.Request(URL, headers={"Authorization": "Basic " + auth, "User-Agent": "reewii-agent"})
try:
    r = op.open(req, timeout=120)
    body = r.read().decode("utf-8", "replace")
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read()[:300].decode("utf-8", "replace"))
    sys.exit(1)

d = json.loads(body)
info = d.get("info", d)
desc = info.get("description", "") or ""
print("HTTP", r.status)
print("title      :", info.get("title"))
print("subtitle   :", info.get("subtitle"))
print("lastUpdated:", info.get("lastUpdated"))
print("version    :", (info.get("versionNumber") or info.get("currentVersionNumber")))
print("desc chars :", len(desc))
print("has DOI    :", "10.5281/zenodo.25243603" in desc)
print("has Cite as:", "Cite as" in desc)
print("has v2.3.0 :", "v2.3.0" in desc)
print("files      :", len(d.get("datasetFiles", d.get("files", [])) or []))
print("--- first 700 chars ---")
print(desc[:700])
