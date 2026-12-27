# -*- coding: utf-8 -*-
"""Show the unresolved collision(s) with candidate variants, for a manual decision."""
import io, json

p = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\title_rewrite_plan.json"
plan = json.loads(io.open(p, encoding="utf-8").read())
seen = {}
dups = []
for q in plan:
    k = q["new"].lower()
    if k in seen:
        dups.append((q["handle"], q["new"], seen[k]))
    seen[k] = q["handle"]
print("dups inside plan:", dups)
for q in plan:
    if q["handle"] in [d[0] for d in dups] + [d[2] for d in dups]:
        print("  ", q["handle"], "|", q["old"], "=>", q["new"])
