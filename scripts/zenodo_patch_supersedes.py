# -*- coding: utf-8 -*-
"""给 Zenodo 25290889 描述开头补一句 supersedes / concept DOI（幂等，先 dry 再 apply）"""
import io, json, os, sys, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
TOK = io.open(os.path.join(ROOT, ".zenodo_token"), encoding="utf-8-sig").read().strip()
API = "https://zenodo.org/api/deposit/depositions/25290889"
H = {"Authorization": "Bearer " + TOK, "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"}

# zenodo.org 在本机 DNS 解析经常失败，直接走 7890 代理（出口 23.247.137.192）
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))

LEAD = ('<p><strong>This record is v2.2.0 and supersedes '
        '<a href="https://doi.org/10.5281/zenodo.25243604">10.5281/zenodo.25243604</a> '
        '(v2.0.0, 16 tables, 170 rows), which must not be cited.</strong> '
        'The concept DOI <a href="https://doi.org/10.5281/zenodo.25243603">10.5281/zenodo.25243603</a> '
        'always resolves to the newest release; the version DOI for this data is 10.5281/zenodo.25290889. '
        'Superseded snapshot on figshare: 10.6084/m9.figshare.35336998.</p>')


def call(url, method="GET", payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=H, method=method)
    with OPENER.open(req, timeout=90) as r:
        return r.status, json.loads(r.read().decode())


st, dep = call(API)
md = dep["metadata"]
desc = md.get("description", "")
print("status", st, "| state", dep.get("state"), "| desc len", len(desc))
print("already has 25243604:", "25243604" in desc)

if "25243604" in desc:
    print("no change needed"); sys.exit(0)

new_desc = LEAD + desc
md2 = dict(md)
md2["description"] = new_desc
print("new desc len", len(new_desc))
print("HEAD:", new_desc[:120])

if "--apply" not in sys.argv:
    print("dry run only (add --apply)")
    sys.exit(0)

st2, out = call(API, "PUT", {"metadata": md2})
print("PUT status", st2, "| state:", out.get("state"), "| doi:", out.get("doi"))
print("server desc len", len(out["metadata"]["description"]),
      "| has 25243604:", "25243604" in out["metadata"]["description"])
