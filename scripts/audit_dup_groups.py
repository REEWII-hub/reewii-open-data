# -*- coding: utf-8 -*-
"""Audit duplicate collection groups: size + menu references (menus-full.json keyed by handle)."""
import io, json

D = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
cols = json.load(io.open(D + r"\collections.json", encoding="utf-8"))
if isinstance(cols, list):
    cols = {c["handle"]: c.get("productsCount", 0) for c in cols}
menus = json.load(io.open(D + r"\menus-full.json", encoding="utf-8"))

refs = {}


def walk(node, menu, parent):
    items = node.get("items") or []
    for it in items:
        title = it.get("title") or ""
        url = it.get("url") or ""
        if "/collections/" in url:
            h = url.split("/collections/")[1].split("?")[0].split("/")[0]
            refs.setdefault(h, []).append({"menu": menu, "parent": parent, "title": title,
                                           "id": it.get("id")})
        walk(it, menu, title)


for handle, m in menus.items():
    walk(m, handle, "")

groups = [
    ("glam-storage-cabinets", "traditional-cabinets"),
    ("glam-bookcases", "traditional-bookcases"),
    ("rustic-chairs", "traditional-chair"),
    ("glam-dining", "traditional-dining"),
]
for a, b in groups:
    print("=" * 74)
    for h in (a, b):
        print("  %-26s products=%-5s menus=%s" %
              (h, cols.get(h), json.dumps(refs.get(h), ensure_ascii=False) if refs.get(h) else "NO"))

print("\ntotal menu-referenced collection handles:", len(refs))
