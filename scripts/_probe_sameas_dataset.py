# -*- coding: utf-8 -*-
"""看两件事：
1) Organization.sameAs 现在覆盖哪些阵地（缺哪个高权重阵地）
2) 数据页 Dataset schema 的字段齐不齐（dateModified / version / identifier / citation / isBasedOn）
"""
import json
import re
import sys
import urllib.request

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa: E402

CLEAN = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Cache-Control": "no-cache"}


def ld(url):
    html = CLEAN.open(urllib.request.Request(url, headers=UA), timeout=45).read().decode("utf-8", "replace")
    out = []
    for m in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html, re.S | re.I):
        try:
            j = json.loads(m.group(1).strip())
        except Exception:
            continue
        for it in (j if isinstance(j, list) else [j]):
            if isinstance(it, dict) and "@graph" in it:
                out.extend([x for x in it["@graph"] if isinstance(x, dict)])
            elif isinstance(it, dict):
                out.append(it)
    return out


print("=== Organization.sameAs ===")
for b in ld("https://reewii.com/"):
    if b.get("@type") == "Organization":
        print("keys:", sorted(b.keys()))
        same = b.get("sameAs") or []
        print("sameAs count:", len(same))
        for s in same:
            print("   ", s)
print()

print("=== Dataset schema (sofa-sizes) ===")
for b in ld("https://reewii.com/pages/sofa-sizes"):
    if b.get("@type") in ("Dataset", ["Dataset"]):
        for k in sorted(b.keys()):
            v = b[k]
            sv = json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v
            print("   %-16s %s" % (k, sv[:150]))
print()
print("=== 集合页 CollectionPage 字段 (dining-chairs) ===")
for b in ld("https://reewii.com/collections/dining-chairs"):
    if b.get("@type") == "CollectionPage":
        for k in sorted(b.keys()):
            v = b[k]
            sv = json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v
            print("   %-16s %s" % (k, sv[:150]))
