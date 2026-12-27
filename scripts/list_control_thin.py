# -*- coding: utf-8 -*-
"""List thin collections that are in menus but NOT marked noindex (control group)."""
import io, json

D = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
cols = json.load(io.open(D + r"\collections.json", encoding="utf-8"))
if isinstance(cols, list):
    cols = {c["handle"]: c.get("productsCount", c.get("count", 0)) for c in cols}
menus = json.load(io.open(D + r"\menus-full.json", encoding="utf-8"))
cand = set(h for h, n in json.load(io.open(D + r"\noindex-candidates.json", encoding="utf-8")))

refs = set()


def walk(node):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "url" and isinstance(v, str) and "/collections/" in v:
                refs.add(v.split("/collections/")[1].split("?")[0].split("/")[0])
            walk(v)
    elif isinstance(node, list):
        for x in node:
            walk(x)


walk(menus)
rows = []
for h in refs:
    n = cols.get(h)
    if n is None:
        continue
    if 0 < n < 10 and h not in cand:
        rows.append((h, n))
rows.sort(key=lambda t: t[1])
print("control candidates:", len(rows))
for h, n in rows[:20]:
    print("  %-42s %s" % (h, n))
