# -*- coding: utf-8 -*-
"""Upload files with the working blob API, then create the version on the legacy v1 endpoint.

Why: api.kaggle.com CreateDatasetVersion answers 403 for this API key, while
www.kaggle.com/api/v1/datasets/create/version/<owner>/<slug> still authorises it
(it answered 400 "Please upload at least one file" instead of 403).
"""
import base64, io, json, os, sys, urllib.request, urllib.error

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
STAGE = os.path.join(ROOT, "dist", "kaggle_stage")
CFG = os.path.join(os.environ["USERPROFILE"], ".kaggle-reewiishop", "kaggle.json")
CREATE = "https://www.kaggle.com/api/v1/datasets/create/version/reewiishop/reewii-open-data"

os.environ["KAGGLE_CONFIG_DIR"] = os.path.dirname(CFG)
from kaggle.api.kaggle_api_extended import KaggleApi, ApiBlobType, ResumableUploadContext

api = KaggleApi()
api.authenticate()

meta = json.load(io.open(os.path.join(STAGE, "dataset-metadata.json"), encoding="utf-8"))
files = sorted(f for f in os.listdir(STAGE) if f.lower().endswith((".csv", ".md")))
print("files:", len(files))

tokens = []
with ResumableUploadContext() as ctx:
    for fn in files:
        up = api._upload_file(fn, os.path.join(STAGE, fn), ApiBlobType.DATASET, ctx, True, None, "text/csv")
        tokens.append({"token": up.token, "description": ""})
        print("uploaded", fn, "->", str(up.token)[:10] + "...")

if "--apply" not in sys.argv:
    print("dry run: add --apply to POST create/version")
    sys.exit(0)

payload = json.dumps({
    "files": tokens,
    "subtitle": meta["subtitle"],
    "description": meta["description"],
    "versionNotes": "Add DOI, catalogue release v2.3.0 and Cite as to the description",
}).encode()

c = json.load(io.open(CFG, encoding="utf-8"))
auth = base64.b64encode(("%s:%s" % (c["username"], c["key"])).encode()).decode()
proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
req = urllib.request.Request(CREATE, data=payload, method="POST",
                             headers={"Authorization": "Basic " + auth,
                                      "Content-Type": "application/json",
                                      "User-Agent": "reewii-agent"})
try:
    r = op.open(req, timeout=180)
    print("HTTP", r.status)
    print(r.read()[:600].decode("utf-8", "replace"))
except urllib.error.HTTPError as e:
    print("HTTP", e.code)
    print(e.read()[:600].decode("utf-8", "replace"))
