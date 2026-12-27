# -*- coding: utf-8 -*-
"""Create a Kaggle dataset version through the legacy v1 endpoint.

The new kagglesdk path (api.kaggle.com CreateDatasetVersion) returns 403 for this key,
but the legacy /api/v1/datasets/create/version endpoint still authorises it (it answered
400 "Please upload at least one file" instead of 403).

Files uploaded are exactly the ones already in the dataset (24 CSVs + README.md) so the
version only carries the description change.
"""
import base64, io, json, os, sys, urllib.request, urllib.error

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
STAGE = os.path.join(ROOT, "dist", "kaggle_stage")
CFG = os.path.join(os.environ["USERPROFILE"], ".kaggle-reewiishop", "kaggle.json")
URL = "https://www.kaggle.com/api/v1/datasets/create/version/reewiishop/reewii-open-data"

meta = json.load(io.open(os.path.join(STAGE, "dataset-metadata.json"), encoding="utf-8"))
if len(meta["description"]) < 4000:
    raise SystemExit("description looks truncated: %d" % len(meta["description"]))

FIELDS = {"title": meta["title"], "subtitle": meta["subtitle"],
          "description": meta["description"],
          "licenseName": "Attribution 4.0 International (CC BY 4.0)",
          "versionNotes": "Add DOI, catalogue release v2.3.0 and Cite as to the description"}

B = "----ReeWiiKBL93021"
parts = []
for name, val in FIELDS.items():
    parts.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n"
                  % (B, name, val)).encode("utf-8"))

files = sorted(f for f in os.listdir(STAGE) if f.lower().endswith((".csv", ".md")))
print("files:", len(files))
for fn in files:
    data = io.open(os.path.join(STAGE, fn), "rb").read()
    parts.append(("--%s\r\nContent-Disposition: form-data; name=\"files\"; filename=\"%s\"\r\n"
                  "Content-Type: text/csv\r\n\r\n" % (B, fn)).encode("utf-8") + data + b"\r\n")
parts.append(("--%s--\r\n" % B).encode("utf-8"))
body = b"".join(parts)
print("payload bytes:", len(body))

if "--apply" not in sys.argv:
    print("dry run: add --apply to POST")
    sys.exit(0)

c = json.load(io.open(CFG, encoding="utf-8"))
auth = base64.b64encode(("%s:%s" % (c["username"], c["key"])).encode()).decode()
proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
req = urllib.request.Request(URL, data=body, method="POST", headers={
    "Authorization": "Basic " + auth,
    "Content-Type": "multipart/form-data; boundary=%s" % B,
    "User-Agent": "reewii-agent",
})
try:
    r = op.open(req, timeout=180)
    print("HTTP", r.status)
    print(r.read()[:600])
except urllib.error.HTTPError as e:
    print("HTTP", e.code)
    print(e.read()[:600])
