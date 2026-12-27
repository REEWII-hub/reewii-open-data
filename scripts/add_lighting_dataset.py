# -*- coding: utf-8 -*-
"""把 lighting-placement 并入数据集：data/ 放文件 + datasets.json 加一条 + 校验字段完整性。"""
import csv, io, json, shutil, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"

shutil.copyfile(ROOT + r"\dist\lighting-placement.csv", ROOT + r"\data\lighting-placement.csv")

raw = io.open(ROOT + r"\datasets.json", "rb").read()
try:
    txt = raw.decode("utf-8")
    enc = "utf-8"
except UnicodeDecodeError as e:
    print("utf-8 decode failed:", e)
    txt = raw.decode("utf-8", "replace")
    enc = "utf-8(replace)"
print("decode:", enc, "bytes:", len(raw))
idx = json.loads(txt)
print("datasets before:", len(idx["datasets"]))

ENTRY = {
    "key": "lighting-placement",
    "version": "1.0.0",
    "name": "ReeWii Lighting Placement Dataset",
    "homepage": "https://reewii.com/pages/lighting-placement",
    "numeric": [
        "surface_height_in",
        "bottom_above_surface_min_in",
        "bottom_above_surface_max_in",
        "bottom_above_floor_min_in",
        "bottom_above_floor_max_in",
    ],
    "required": [
        "id", "context", "fixture", "reference_surface",
        "source_type", "source_ref", "source_url", "last_verified",
    ],
    "needs_url": ["published_guidance"],
    "source_types": {
        "published_guidance": (
            "Fixture installation heights and spacings as published by lighting brands and home-improvement "
            "guides: pendant 30-36 in above a counter, sconce centre 60-66 in above the floor, recessed spacing "
            "half the ceiling height. Each row carries the publisher and a link to the page the number came from."
        ),
    },
}

keys = {d["key"] for d in idx["datasets"]}
if "lighting-placement" in keys:
    print("already present, skip append")
else:
    idx["datasets"].append(ENTRY)
    io.open(ROOT + r"\datasets.json", "w", encoding="utf-8", newline="\n").write(
        json.dumps(idx, ensure_ascii=False, indent=2) + "\n")
    print("appended")

# 校验：required 列都在 CSV 表头里
hdr = next(csv.reader(io.open(ROOT + r"\data\lighting-placement.csv", encoding="utf-8")))
miss = [c for c in ENTRY["required"] if c not in hdr]
print("csv cols:", len(hdr), "missing required:", miss)
rows = sum(1 for _ in io.open(ROOT + r"\data\lighting-placement.csv", encoding="utf-8")) - 1
print("rows:", rows)

idx2 = json.loads(io.open(ROOT + r"\datasets.json", encoding="utf-8").read())
total = 0
for d in idx2["datasets"]:
    n = sum(1 for _ in io.open(ROOT + r"\data\%s.csv" % d["key"], encoding="utf-8")) - 1
    total += n
print("datasets:", len(idx2["datasets"]), "total rows:", total)
