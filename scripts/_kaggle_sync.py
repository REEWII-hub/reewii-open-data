# -*- coding: utf-8 -*-
"""Kaggle 数据集卡片口径更新：拉当前 metadata → 打补丁 → 只更新 metadata（不动数据文件）。"""
import io
import json
import os
import re
import sys

os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7890"
os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"

from kaggle.api.kaggle_api_extended import KaggleApi  # noqa: E402

SLUG = "reewiishop/reewii-open-data"
WORK = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\_kaggle_meta"
os.makedirs(WORK, exist_ok=True)

PAIRS = [
    (r"v2\.2\.0", "v2.4.0"),
    (r"data v2\.2\.0 \(catalogue release v2\.3\.0\)", "v2.4.0"),
    (r"275 rows across 24 tables", "287 rows across 25 tables"),
    (r"24 tables and 275 rows", "25 tables and 287 rows"),
    (r"24 US furniture sizing", "25 US furniture sizing"),
    (r"10\.5281/zenodo\.25290889", "10.5281/zenodo.25448057"),
    (r"last verified 2026-12-16", "last verified 2026-12-20"),
    (r"275 rows, 24 tables", "287 rows, 25 tables"),
    (r"24 tables", "25 tables"),
    (r"275 rows", "287 rows"),
]

api = KaggleApi()
api.authenticate()
api.dataset_metadata(SLUG, WORK)
meta_path = None
for fn in os.listdir(WORK):
    if fn.endswith(".json"):
        meta_path = os.path.join(WORK, fn)
print("metadata file:", meta_path)

raw = io.open(meta_path, encoding="utf-8").read()
meta = json.loads(raw)
node = meta.get("info") or meta
before_desc = node.get("description") or ""
before_sub = node.get("subtitle") or ""

def patch(s):
    n = 0
    for pat, rep in PAIRS:
        s2, c = re.subn(pat, rep, s)
        s = s2
        n += c
    return s, n

new_desc, n1 = patch(before_desc)
new_sub, n2 = patch(before_sub or "")
print("desc replacements:", n1, "| subtitle replacements:", n2)
print("subtitle:", before_sub, "->", new_sub)

node["description"] = new_desc
node["subtitle"] = new_sub
if "info" in meta:
    meta["info"] = node
else:
    meta = node

io.open(meta_path, "w", encoding="utf-8").write(json.dumps(meta, ensure_ascii=False, indent=2))
if len(sys.argv) > 1 and sys.argv[1] == "--apply":
    api.dataset_metadata_update(SLUG, WORK)
    print("UPDATED")
else:
    print("dry-run (pass --apply to push)")
    print("desc head:", new_desc[:260].replace("\n", " | "))
