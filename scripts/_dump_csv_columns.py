# -*- utf-8 -*-
"""列出 25 个 CSV 的列与首行，并找 slug→csv 映射来源。"""
import glob, json, os

files = sorted(glob.glob("dist/huggingface/data/*.csv"))
for f in files:
    with open(f, encoding="utf-8-sig") as fh:
        head = fh.readline().strip()
        row = fh.readline().strip()
    print("==", os.path.basename(f))
    print("   列:", head[:200])
    print("   首行:", row[:240])

for cand in ["content/datasets.json", "datasets.json", "dist/datasets.json", "public/datasets.json"]:
    print(cand, os.path.exists(cand))
