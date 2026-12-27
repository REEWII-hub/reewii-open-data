# -*- coding: utf-8 -*-
"""丢弃刚才那个无效 draft，让记录保持原状（随后走 UI 改）"""
import io, json, os, urllib.request, urllib.error

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
TOK = io.open(os.path.join(ROOT, ".zenodo_token"), encoding="utf-8-sig").read().strip()
H = {"Authorization": "Bearer " + TOK, "Accept": "application/json", "User-Agent": "Mozilla/5.0 Chrome/131.0"}
OP = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))

def call(method, url):
    req = urllib.request.Request(url, headers=H, method=method)
    try:
        with OP.open(req, timeout=90) as r:
            return r.status, r.read().decode()[:300]
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]

print("DELETE draft ->", call("DELETE", "https://zenodo.org/api/records/25290889/draft"))
s, b = call("GET", "https://zenodo.org/api/records/25290889")
print("record still ->", s, "| published desc has 25243604:", "25243604" in b)
