# -*- coding: utf-8 -*-
"""Look at the full text of over-long product titles to find a mechanical pattern."""
import io, json

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
aud = json.load(io.open(BASE + r"\dist\product_title_audit.json", encoding="utf-8"))
lt = sorted(aud["issues"]["long_title"], key=lambda p: -len(p["title"]))
for p in lt[:25]:
    print("\n[%3d] %s" % (len(p["title"]), p["handle"][:44]))
    print("     ", p["title"])
