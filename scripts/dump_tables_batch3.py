# -*- coding: utf-8 -*-
import csv, io, os, glob
d = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\kaggle_stage"
want = ["bookshelf-depth", "sideboard-depth", "nightstand-height", "closet-depth", "wardrobe-closet-depth",
        "dresser-clearance", "crib-clearance", "laundry-clearance", "bathroom-vanity-clearance",
        "doorway-stair-clearance", "bedroom-circulation", "curtain-rod-length", "wall-art-height"]
for w in want:
    p = os.path.join(d, w + ".csv")
    if not os.path.exists(p):
        hits = glob.glob(os.path.join(d, w + "*.csv"))
        p = hits[0] if hits else None
    if not p:
        print("MISSING", w)
        continue
    rows = list(csv.DictReader(io.open(p, encoding="utf-8-sig")))
    print("=====", os.path.basename(p), "rows:", len(rows))
    for r in rows:
        vals = " | ".join("%s=%s" % (k, v) for k, v in r.items()
                          if v and k not in ("source_url", "last_verified", "source_ref", "id"))
        print("  " + vals[:300])
