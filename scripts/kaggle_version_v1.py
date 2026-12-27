# -*- coding: utf-8 -*-
"""Kaggle legacy flow: upload each file for a token, then POST the JSON body to create/version."""
import base64, io, json, os, sys, urllib.request, urllib.error

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
STAGE = os.path.join(ROOT, "dist", "kaggle_stage")
CFG = os.path.join(os.environ["USERPROFILE"], ".kaggle-reewiishop", "kaggle.json")
UPLOAD = "https://www.kaggle.com/api/v1/datasets/upload/file"
CREATE = "https://www.kaggle.com/api/v1/datasets/create/version/reewiishop/reewii-open-data"

c = json.load(io.open(CFG, encoding="utf-8"))
AUTH = base64.b64encode(("%s:%s" % (c["username"], c["key"])).encode()).decode()
proxy = "http://127.0.0.1:7890"
OP = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))


def post(url, data, ctype):
    req = urllib.request.Request(url, data=data, method="POST",
                                 headers={"Authorization": "Basic " + AUTH,
                                          "Content-Type": ctype, "User-Agent": "reewii-agent"})
    try:
        r = OP.open(req, timeout=180)
        return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


meta = json.load(io.open(os.path.join(STAGE, "dataset-metadata.json"), encoding="utf-8"))
files = sorted(f for f in os.listdir(STAGE) if f.lower().endswith((".csv", ".md")))
print("files:", len(files))

B = "----ReeWiiUp1"
tokens = []
for fn in files:
    raw = io.open(os.path.join(STAGE, fn), "rb").read()
    body = (("--%s\r\nContent-Disposition: form-data; name=\"file\"; filename=\"%s\"\r\n"
             "Content-Type: text/csv\r\n\r\n" % (B, fn)).encode() + raw + ("\r\n--%s--\r\n" % B).encode())
    st, out = post(UPLOAD + "?fileName=" + fn, body, "multipart/form-data; boundary=%s" % B)
    if st != 200:
        print("upload FAIL", fn, st, out[:200])
        sys.exit(1)
    tok = json.loads(out)["token"]
    tokens.append({"token": tok})
    print("uploaded", fn, "->", tok[:12] + "...")

payload = json.dumps({
    "files": tokens,
    "subtitle": meta["subtitle"],
    "description": meta["description"],
    "versionNotes": "Add DOI, catalogue release v2.3.0 and Cite as to the description",
}).encode()
print("posting create/version ...")
st, out = post(CREATE, payload, "application/json")
print("HTTP", st)
print(out[:500])
