# -*- coding: utf-8 -*-
"""看 /pages/open-data 的 DataCatalog 里到底列了几个 dataset、缺哪个；
以及 /pages/lighting-placement 现有 JSON-LD 是什么。"""
import json
import re
import urllib.request

BASE = "https://reewii.com"


def fetch(url, retries=3):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"})
    last = None
    for i in range(retries):
        try:
            with opener.open(req, timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            last = e
    raise last


def blocks(html):
    out = []
    for m in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
                         html, re.S | re.I):
        try:
            out.append(json.loads(m.group(1).strip()))
        except Exception as e:
            out.append({"_parse_error": str(e), "_head": m.group(1).strip()[:120]})
    return out


def types_of(nodes, acc=None):
    acc = [] if acc is None else acc
    for n in nodes if isinstance(nodes, list) else [nodes]:
        if isinstance(n, dict):
            if "@type" in n:
                t = n["@type"]
                acc.append(t if isinstance(t, str) else str(t))
            for v in n.values():
                types_of(v, acc)
        elif isinstance(n, list):
            types_of(n, acc)
    return acc


print("=" * 70)
print("open-data")
html = fetch(BASE + "/pages/open-data")
bs = blocks(html)
for i, b in enumerate(bs):
    print("  block %d types=%s keys=%s" % (i, types_of(b), list(b)[:8] if isinstance(b, dict) else type(b)))
    if isinstance(b, dict) and "itemListElement" in json.dumps(b)[:200000]:
        pass
# 找 DataCatalog 的 itemListElement
def find_catalog(node, acc):
    if isinstance(node, dict):
        if "DataCatalog" in str(node.get("@type", "")):
            acc.append(node)
        for v in node.values():
            find_catalog(v, acc)
    elif isinstance(node, list):
        for v in node:
            find_catalog(v, acc)
    return acc

cats = find_catalog(bs, [])
print("  DataCatalog nodes:", len(cats))
for c in cats:
    items = c.get("dataset") or c.get("itemListElement") or []
    print("  catalog keys:", list(c))
    print("  dataset entries:", len(items))
    names = []
    for it in items:
        n = it.get("name") if isinstance(it, dict) else None
        u = it.get("url") or (it.get("item") or {}).get("@id") if isinstance(it, dict) else None
        names.append((n, u))
    for n, u in names:
        print("    -", n, "|", u)

print()
print("=" * 70)
print("lighting-placement")
html2 = fetch(BASE + "/pages/lighting-placement")
bs2 = blocks(html2)
print("  blocks:", len(bs2))
for i, b in enumerate(bs2):
    print("  block %d types=%s" % (i, types_of(b)))
    print("   ", json.dumps(b, ensure_ascii=False)[:600])
