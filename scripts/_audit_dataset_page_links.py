# -*- coding: utf-8 -*-
"""检查 25 个数据页是否向下链接到对应集合（决定是否补"shop this table"内链块）。"""
import io, json, re, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
raw = json.load(io.open(os.path.join(ROOT, "dist", "dataset_pages_raw.json"), encoding="utf-8"))
print("pages in raw:", len(raw))
for k, v in raw.items():
    body = v if isinstance(v, str) else json.dumps(v)
    cols = len(re.findall(r"/collections/", body))
    pgs = len(re.findall(r"/pages/", body))
    prod = len(re.findall(r"/products/", body))
    print("%-26s %7d chars | /collections/ %d | /pages/ %d | /products/ %d"
          % (k, len(body), cols, pgs, prod))
