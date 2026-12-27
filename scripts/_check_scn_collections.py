# -*- coding: utf-8 -*-
"""核对场景卡片要链接的目标集合是否存在（场景 key -> 候选 handle）。"""
import json
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
hs = set()
for p in range(1, 6):
    try:
        d = json.loads(OP.open(urllib.request.Request(
            "https://reewii.com/collections.json?limit=250&page=%d" % p, headers=UA),
            timeout=90).read().decode())
    except Exception as e:
        print("page", p, "fail", e)
        break
    rows = d.get("collections", [])
    hs |= {c["handle"] for c in rows}
    if len(rows) < 250:
        break
print("total collections:", len(hs))
CAND = {
    "living-room": ["living-room", "living-room-furniture", "shop-living-room"],
    "bedroom": ["bedroom", "shop-bedroom", "bedroom-furniture"],
    "dining-kitchen": ["dining-and-kitchen", "dining-kitchen", "kitchen-dining", "dining-room"],
    "home-office": ["home-office", "office", "office-furniture"],
    "outdoor": ["outdoor", "outdoor-furniture", "patio-and-garden", "garden-outdoor"],
    "storage": ["storage", "storage-and-organization"],
    "small-spaces": ["small-space-furniture", "small-spaces", "apartment-living"],
}
for k, cands in CAND.items():
    hit = [c for c in cands if c in hs]
    print("%-15s -> %s" % (k, hit or "NONE of %s" % cands))
