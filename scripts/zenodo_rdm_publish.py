# -*- coding: utf-8 -*-
"""用 RDM 风格 metadata 打 draft，再发布；失败时打印校验错误"""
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

pub = json.load(io.open(os.path.join(ROOT, r"dist\zenodo_meta_published.json"), encoding="utf-8"))
pm = pub["metadata"]
DESC = pm["description"].replace(" …[truncated]", "")
# 拿完整描述（本地 json 里被截断，重新取一次）
def call(method, url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=H, method=method)
    try:
        with OP.open(req, timeout=90) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {"_raw": "unparsable"}

s, rec = call("GET", BASE)
FULL_DESC = rec["metadata"]["description"]
print("full desc len", len(FULL_DESC))

md = {
    "title": rec["metadata"]["title"],
    "description": (LEAD + FULL_DESC) if "25243604" not in FULL_DESC else FULL_DESC,
    "version": rec["metadata"]["version"],
    "publication_date": rec["metadata"]["publication_date"],
    "doi": rec["metadata"]["doi"],
    "language": rec["metadata"].get("language"),
    "notes": rec["metadata"].get("notes"),
    "keywords": rec["metadata"].get("keywords"),
    "creators": [{"person_or_org": {"type": "organizational", "name": "ReeWii"},
                  "affiliations": [{"name": "ReeWii, reewii.com"}]}],
    "resource_type": {"id": "dataset"},
    "publisher": "Zenodo",
    "rights": [{"id": "cc-by-4.0"}],
    "related_identifiers": [
        {"identifier": "https://reewii.com/pages/open-data", "scheme": "url",
         "relation_type": {"id": "issupplementto"}, "resource_type": {"id": "publication-other"}},
        {"identifier": "https://github.com/REEWII-hub/reewii-open-data/releases/tag/v2.2.0", "scheme": "url",
         "relation_type": {"id": "isversionof"}, "resource_type": {"id": "software"}},
    ],
}
md = {k: v for k, v in md.items() if v not in (None, [], "")}

if "--step" in sys.argv:
    print("creating draft...")
    print(call("POST", BASE + "/draft")[0])
s, r = call("PUT", BASE + "/draft", {"metadata": md})
print("PUT ->", s)
if s not in (200, 201):
    print(json.dumps(r, ensure_ascii=False)[:800]); sys.exit(1)

s, p = call("POST", BASE + "/draft/actions/publish")
print("PUBLISH ->", s)
print(json.dumps(p, ensure_ascii=False)[:800])
