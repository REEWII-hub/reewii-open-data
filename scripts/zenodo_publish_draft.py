# -*- coding: utf-8 -*-
"""发布 25290889 的 metadata-only draft 编辑"""
import io, json, os, urllib.request, urllib.error

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
TOK = io.open(os.path.join(ROOT, ".zenodo_token"), encoding="utf-8-sig").read().strip()
H = {"Authorization": "Bearer " + TOK, "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 Chrome/131.0"}
OP = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))

def call(method, url):
    req = urllib.request.Request(url, headers=H, method=method)
    try:
        with OP.open(req, timeout=90) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, {"_err": e.read().decode()[:400]}

s, d = call("GET", "https://zenodo.org/api/records/25290889/draft")
print("draft status:", s, d.get("status"), "| desc len", len((d.get("metadata") or {}).get("description", "")))

s, p = call("POST", "https://zenodo.org/api/records/25290889/draft/actions/publish")
print("PUBLISH ->", s, "| err:", p.get("_err", ""))
if s in (200, 202):
    print("status:", p.get("status"), "| doi:", p.get("doi"), "| version:", (p.get("metadata") or {}).get("version"),
          "| modified:", p.get("modified"))
    print("desc len:", len((p.get("metadata") or {}).get("description", "")),
          "| has 25243604:", "25243604" in (p.get("metadata") or {}).get("description", ""))
