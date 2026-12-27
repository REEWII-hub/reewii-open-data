# -*- coding: utf-8 -*-
import io, csv, os
BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\kaggle_stage"
FILES = ["dining-table-room.csv", "dining-chair-pullout.csv", "sofa-seat-room.csv", "coffee-table-room.csv",
         "mattress-sizes.csv", "kitchen-island-aisle.csv", "bar-stool-height.csv", "tv-viewing-distance.csv",
         "desk-chair-clearance.csv", "rug-size-room.csv", "furniture-clearances.csv"]
for fn in FILES:
    p = os.path.join(BASE, fn)
    rows = list(csv.reader(io.open(p, encoding="utf-8-sig")))
    print("=====", fn, "rows:", len(rows) - 1)
    print(" | ".join(rows[0]))
    for r in rows[1:]:
        print(" | ".join((c[:110] if c else "") for c in r))
