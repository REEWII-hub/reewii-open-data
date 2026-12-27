# -*- coding: utf-8 -*-
"""打印已发布记录的完整 metadata，用于构造 RDM 形状的 payload"""
import io, json, os, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
TOK = io.open(os.path.join(ROOT, ".zenodo_token"), encoding="utf-8-sig").read().strip()
H = {"Authorization": "Bearer " + TOK, "Accept": "application/json", "User-Agent": "Mozilla/5.0 Chrome/131.0"}
OP = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))

d = json.loads(OP.open(urllib.request.Request("https://zenodo.org/api/records/25290889", headers=H), timeout=90).read().decode())
md = dict(d["metadata"])
md["description"] = md["description"][:120] + " …[truncated]"
io.open(os.path.join(ROOT, r"dist\zenodo_meta_published.json"), "w", encoding="utf-8").write(
    json.dumps({"metadata": md, "access": d.get("access"), "files": d.get("files")}, ensure_ascii=False, indent=2))
print(json.dumps({"metadata": md, "access": d.get("access")}, ensure_ascii=False, indent=2)[:2600])
