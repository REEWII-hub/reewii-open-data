# -*- coding: utf-8 -*-
"""检查镜像产物：data 目录、表格数据来源、脚本残留旧口径。"""
import io
import json
import os
import re

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
DATA = os.path.join(ROOT, "dist", "mirrors", "ghpages", "data")
files = sorted(os.listdir(DATA))
print("mirror data files:", len(files), "| json:", [f for f in files if f.endswith(".json")])

for f in files:
    if f.endswith(".json"):
        j = json.load(io.open(os.path.join(DATA, f), encoding="utf-8"))
        n = len(j) if isinstance(j, list) else len(j.get("tables", j)) if isinstance(j, dict) else "?"
        print("  %s entries=%s has_lighting=%s" % (f, n, "lighting" in json.dumps(j)))

d = io.open(os.path.join(ROOT, "docs", "index.html"), encoding="utf-8").read()
print("script srcs:", re.findall(r'<script[^>]+src="([^"]+)"', d)[:6])
print("json refs:", re.findall(r'["\']([\w./-]*\.json)["\']', d)[:6])
print("li anchors to pages:", len(re.findall(r'reewii\.com/pages/', d)))

p = os.path.join(ROOT, "scripts", "differentiate_mirrors.py")
t = io.open(p, encoding="utf-8").read()
print("differentiate '24 tables' hits:", t.count("24 tables"))
for m in re.finditer(r".{60}24 tables.{40}", t):
    print("   ctx:", re.sub(r"\s+", " ", m.group(0)))
