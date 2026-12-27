# -*- coding: utf-8 -*-
import io, json
BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
rows = json.load(io.open(BASE + r"\dist\meta_desc_candidates.json", encoding="utf-8"))
for i, r in enumerate(rows[:36]):
    print("\n[%02d] %s | %s | $%s | copy %d" % (i, r["handle"][:50], r["type"], r["price"], r["desc_len"]))
    print("    ", r["title"])
