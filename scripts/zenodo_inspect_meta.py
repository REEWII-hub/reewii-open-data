# -*- coding: utf-8 -*-
"""看 draft 与已发布记录的 metadata 结构差异"""
import io, json, os, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
TOK = io.open(os.path.join(ROOT, ".zenodo_token"), encoding="utf-8-sig").read().strip()
H = {"Authorization": "Bearer " + TOK, "Accept": "application/json", "User-Agent": "Mozilla/5.0 Chrome/131.0"}
OP = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))

def get(u):
    return json.loads(OP.open(urllib.request.Request(u, headers=H), timeout=90).read().decode())

for name, u in [("draft", "https://zenodo.org/api/records/25290889/draft"),
                ("published", "https://zenodo.org/api/records/25290889")]:
    d = get(u)
    md = d.get("metadata", {})
    print("=" * 60)
    print(name, "| keys:", sorted(md.keys()))
    print("  creators:", len(md.get("creators") or []), "| resource_type:", md.get("resource_type"))
    print("  related count:", len(md.get("related_identifiers") or []))
    if md.get("related_identifiers"):
        print("  rel[0]:", json.dumps(md["related_identifiers"][0], ensure_ascii=False)[:200])
    print("  desc len:", len(md.get("description", "")))
