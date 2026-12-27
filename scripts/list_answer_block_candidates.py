# -*- coding: utf-8 -*-
"""Print one existing answer_block sample + candidate handles by keyword."""
import io, csv, re

CSV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\reewii-collection-answerblock-inventory.csv"
rows = list(csv.DictReader(io.open(CSV, encoding="utf-8-sig")))
print("total", len(rows))
kw = ["sofa", "sectional", "bed", "mattress", "dining-table", "dining-chair", "bar-stool", "stool",
      "tv-stand", "dresser", "nightstand", "closet", "rug", "coffee-table", "bookshelf", "sideboard",
      "crib", "desk", "vanity", "curtain", "wall-art", "laundry", "kitchen-island", "bench"]
bad = ("sale", "gift", "christmas", "clearance", "promo")
cand = []
for r in rows:
    h = r["handle"]
    if r["has_answer_block"] == "yes" or any(b in h for b in bad):
        continue
    for k in kw:
        if k in h:
            cand.append((k, int(r["products"]), h, r["title"]))
            break
cand.sort(key=lambda x: (x[0], -x[1]))
print("candidates:", len(cand))
for c in cand:
    print("  %-14s %5d  %s  | %s" % (c[0], c[1], c[2], c[3][:40]))
