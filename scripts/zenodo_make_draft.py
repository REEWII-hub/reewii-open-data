# -*- coding: utf-8 -*-
"""尝试用 InvenioRDM 的 draft 机制编辑已发布记录的元数据（不创建新版本）"""
import io, json, os, urllib.request, urllib.error

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
TOK = io.open(os.path.join(ROOT, ".zenodo_token"), encoding="utf-8-sig").read().strip()
H = {"Authorization": "Bearer " + TOK, "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 Chrome/131.0"}
OP = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))

def call(method, url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=H, method=method)
    try:
        with OP.open(req, timeout=60) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()

s, b = call("POST", "https://zenodo.org/api/records/25290889/draft")
print("POST draft ->", s, b[:300].replace("\n", " "))
if s in (200, 201):
    d = json.loads(b)
    print("draft id:", d.get("id"), "| is_published:", d.get("is_published"),
          "| versions:", d.get("versions", {}).get("is_latest"))
