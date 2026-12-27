# -*- coding: utf-8 -*-
"""在 draft 上改 25290889 描述，再发布（metadata-only，不产生新版本）"""
import io, json, os, sys, urllib.request, urllib.error

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
TOK = io.open(os.path.join(ROOT, ".zenodo_token"), encoding="utf-8-sig").read().strip()
BASE = "https://zenodo.org/api/records/25290889"
H = {"Authorization": "Bearer " + TOK, "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 Chrome/131.0"}
OP = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))

LEAD = ('<p><strong>This record is v2.2.0 and supersedes '
        '<a href="https://doi.org/10.5281/zenodo.25243604">10.5281/zenodo.25243604</a> '
        '(v2.0.0, 16 tables, 170 rows), which must not be cited.</strong> '
        'The concept DOI <a href="https://doi.org/10.5281/zenodo.25243603">10.5281/zenodo.25243603</a> '
        'always resolves to the newest release; the version DOI for this data is 10.5281/zenodo.25290889. '
        'Superseded snapshot on figshare: 10.6084/m9.figshare.35336998.</p>')


def call(method, url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=H, method=method)
    try:
        with OP.open(req, timeout=90) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, {"_err": e.read().decode()[:300]}


s, d = call("GET", BASE + "/draft")
print("GET draft ->", s, "| is_published:", d.get("is_published"), "| status:", d.get("status"))
desc = (d.get("metadata") or {}).get("description", "")
print("draft desc len", len(desc), "| has 25243604:", "25243604" in desc)
if "25243604" in desc:
    print("already patched in draft"); sys.exit(0)

new_desc = LEAD + desc
md = dict(d.get("metadata") or {})
md["description"] = new_desc
s, r = call("PUT", BASE + "/draft", {"metadata": md})
print("PUT ->", s, "| err:", r.get("_err", ""))
if s not in (200, 201):
    sys.exit(1)
print("after patch desc len", len(r["metadata"]["description"]))

if "--publish" in sys.argv:
    s, p = call("POST", BASE + "/draft/actions/publish")
    print("PUBLISH ->", s, "| err:", p.get("_err", ""))
    if s in (200, 202):
        print("state:", p.get("status"), "| doi:", p.get("doi"), "| modified:", p.get("modified"))
else:
    print("draft only (add --publish to publish the metadata edit)")
