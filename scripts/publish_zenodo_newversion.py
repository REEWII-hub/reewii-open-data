# -*- coding: utf-8 -*-
"""Python 版 newversion 发布（node fetch 在本机解析 zenodo.org 失败；本机 DNS 不稳，统一走本地代理）。
幂等：若记录上已有未发布的草稿，就复用，不再新建。"""
import io, json, os, sys, urllib.request, urllib.error

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
RECORD = "25290889"
TOKEN = os.environ["ZENODO_TOKEN"]
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
BASE = "https://zenodo.org"
H = {"Authorization": "Bearer " + TOKEN, "User-Agent": UA, "Accept": "application/json"}
_proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or "http://127.0.0.1:7890"
_opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": _proxy, "https": _proxy}))

VERSION = io.open(ROOT + r"\dist\zenodo-version.txt", encoding="utf-8").read().strip()
meta = json.loads(io.open(ROOT + r"\dist\zenodo-metadata.json", encoding="utf-8").read())["metadata"]
zipname = "reewii-open-data-v%s.zip" % VERSION
zippath = ROOT + r"\dist\%s" % zipname


def call(url, method="GET", data=None, ctype=None, raw=False):
    hdr = dict(H)
    if ctype:
        hdr["Content-Type"] = ctype
    req = urllib.request.Request(url, data=data, headers=hdr, method=method)
    try:
        r = _opener.open(req, timeout=300)
        body = r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError("%s %s -> %s %s" % (method, url, e.code, e.read()[:400]))
    if raw or not body:
        return body
    return json.loads(body)


# 0. 用显式指定的草稿；否则复用；否则开新版本
DRAFT = os.environ.get("ZENODO_DRAFT_ID")
if DRAFT:
    draft_id = int(DRAFT)
    draft_url = "%s/api/deposit/depositions/%s" % (BASE, draft_id)
    print("given draft", draft_id)
else:
    rec = call("%s/api/deposit/depositions/%s" % (BASE, RECORD))
    latest = (rec.get("links") or {}).get("latest_draft")
    if latest and int(latest.rstrip("/").rsplit("/", 1)[-1]) != int(RECORD):
        draft_id = int(latest.rstrip("/").rsplit("/", 1)[-1])
        draft_url = latest if latest.startswith("http") else "%s/api/deposit/depositions/%s" % (BASE, draft_id)
        print("reuse draft", draft_id)
    else:
        draft = call("%s/api/deposit/depositions/%s/actions/newversion" % (BASE, RECORD), method="POST")
        draft_id = draft["id"]
        draft_url = draft["links"].get("latest_draft") or "%s/api/deposit/depositions/%s" % (BASE, draft_id)
        print("new draft  ", draft_id)

cur = call(draft_url)
print("draft state %s   files %d" % (cur.get("state"), len(cur.get("files") or [])))
for f in cur.get("files") or []:
    call("%s/api/deposit/depositions/%s/files/%s" % (BASE, draft_id, f["id"]), method="DELETE", raw=True)
    print("  deleted", f.get("filename") or f["id"])

bucket = cur["links"]["bucket"]
with io.open(zippath, "rb") as fh:
    call("%s/%s" % (bucket, zipname), method="PUT", data=fh.read(), ctype="application/octet-stream", raw=True)
print("uploaded", zipname, "%.0f KB" % (os.path.getsize(zippath) / 1024))

call(draft_url, method="PUT", data=json.dumps({"metadata": meta}).encode(), ctype="application/json")
print("metadata  v%s | %s" % (meta["version"], meta["title"][:64]))

done = call("%s/api/deposit/depositions/%s/actions/publish" % (BASE, draft_id), method="POST")
print("PUBLISHED", done.get("doi"), done.get("links", {}).get("html"))
print("concept   ", done.get("conceptdoi"))
io.open(ROOT + r"\dist\zenodo-doi.txt", "w", encoding="utf-8").write(
    "%s\n%s\n" % (done.get("doi"), done.get("links", {}).get("html")))
