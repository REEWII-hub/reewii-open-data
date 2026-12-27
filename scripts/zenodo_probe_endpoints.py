# -*- coding: utf-8 -*-
"""探测 Zenodo 对已发布记录改元数据的可用端点"""
import io, json, os, urllib.request, urllib.error

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
TOK = io.open(os.path.join(ROOT, ".zenodo_token"), encoding="utf-8-sig").read().strip()
H = {"Authorization": "Bearer " + TOK, "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 Chrome/131.0"}
OP = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))

def probe(method, url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=H, method=method)
    try:
        with OP.open(req, timeout=60) as r:
            b = r.read().decode()
            return r.status, b[:200]
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]
    except Exception as e:
        return "ERR", str(e)[:150]

tests = [
    ("GET", "https://zenodo.org/api/records/25290889/draft"),
    ("GET", "https://zenodo.org/api/records/25290889/versions"),
    ("GET", "https://zenodo.org/api/records/25290889"),
    ("GET", "https://zenodo.org/api/deposit/depositions/25290889/files"),
]
for m, u in tests:
    s, b = probe(m, u)
    print(m, u.split("zenodo.org")[1], "->", s, b[:160].replace("\n", " "))
