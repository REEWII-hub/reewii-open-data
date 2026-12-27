# -*- coding: utf-8 -*-
"""精确 dump 兄弟页里 @type=Dataset 的节点（排除面包屑里的 Dataset 字眼）。"""
import json
import re
import urllib.request

opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
req = urllib.request.Request("https://reewii.com/pages/bar-stool-height", headers={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"})
html = opener.open(req, timeout=60).read().decode("utf-8", "replace")

found = 0
for m in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html, re.S | re.I):
    raw = m.group(1).strip()
    try:
        obj = json.loads(raw)
    except Exception:
        continue
    top = obj if isinstance(obj, list) else [obj]
    for node in top:
        if isinstance(node, dict) and "Dataset" in str(node.get("@type")):
            found += 1
            print(json.dumps(node, ensure_ascii=False, indent=2))
            start = m.start()
            print("\n--- context before (300 chars) ---")
            print(html[max(0, start - 300):start].replace("\n", " ")[-300:])
            print("\n--- context after (200 chars) ---")
            print(html[m.end():m.end() + 200].replace("\n", " ")[:200])
print("\nfound Dataset nodes:", found)
