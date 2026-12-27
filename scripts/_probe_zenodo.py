# -*- coding: utf-8 -*-
"""诊断 check_version_consistency.py 的 Zenodo 取值为什么回落。"""
import json
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
URLS = [
    "https://zenodo.org/records/25243603/export/json",
    "https://zenodo.org/api/records/25243603",
    "https://zenodo.org/api/records/25243603/versions/latest",
]
op = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
for u in URLS:
    try:
        raw = op.open(urllib.request.Request(u, headers={**UA, "Accept": "application/json"}), timeout=45).read()
        j = json.loads(raw.decode())
        meta = j.get("metadata", j) or {}
        print("OK  ", u)
        print("     len=%d  keys=%s" % (len(raw), list(j.keys())[:8]))
        print("     version=%r  id=%r" % (meta.get("version"), j.get("id")))
    except Exception as e:
        print("FAIL", u, "->", type(e).__name__, e)
