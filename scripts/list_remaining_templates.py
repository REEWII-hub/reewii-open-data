# -*- coding: utf-8 -*-
"""List remaining template-body collections with product counts, flagging blocked ones."""
import io, json, re, sys

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
data = json.load(io.open(BASE + r"\template_bodies.json", encoding="utf-8"))
rows = data if isinstance(data, list) else data.get("collections", data)

SKIP = {
    # mismatched selection: body would amplify the error
    "dining-and-kitchen", "living-room-chairs-and-seating", "bedding-and-textiles-bedding-and-blankets",
    "holiday-decorations", "other", "industrial-and-area-lights", "bar-tools-and-glassware", "desk-lamps",
    "home-office", "party-packs-and-favors",
    # full duplicate of an already-written page
    "bath-mats-and-rugs", "fire-pits", "bed-sheets-2",
}

live = [r for r in rows if r.get("handle") not in SKIP]
dead = [r for r in rows if r.get("handle") in SKIP]
print("total remaining:", len(rows), "| writable:", len(live), "| blocked:", len(dead))
print("\n--- writable, by product count ---")
for r in sorted(live, key=lambda x: -int(x.get("products") or 0)):
    print("%5d  %-52s %3dw" % (int(r.get("products") or 0), r["handle"], int(r.get("words") or 0)))
print("\n--- blocked ---")
for r in sorted(dead, key=lambda x: -int(x.get("products") or 0)):
    print("%5d  %-52s %3dw" % (int(r.get("products") or 0), r["handle"], int(r.get("words") or 0)))
