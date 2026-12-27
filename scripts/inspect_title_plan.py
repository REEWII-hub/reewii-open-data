# -*- coding: utf-8 -*-
"""Inspect the rewrite plan: shortest results, suffix normalisation, duplicates."""
import io, json, collections

p = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\title_rewrite_plan.json"
plan = json.loads(io.open(p, encoding="utf-8").read())
print("plan size:", len(plan))
lens = sorted(p["new_len"] for p in plan)
print("len: min %d  p10 %d  median %d  max %d" % (lens[0], lens[len(lens) // 10],
                                                  lens[len(lens) // 2], lens[-1]))
print("\nshortest 10:")
for q in sorted(plan, key=lambda x: x["new_len"])[:10]:
    print("  %2d  %-40s <= %s" % (q["new_len"], q["new"], q["old"][:52]))

dups = [k for k, v in collections.Counter(p["new"].lower() for p in plan).items() if v > 1]
print("\nduplicate new titles inside plan:", len(dups))
for d in dups[:10]:
    print("  ", d)

bad_ascii = [q["new"] for q in plan if any(ord(c) > 127 for c in q["new"])]
print("non-ascii results:", len(bad_ascii), bad_ascii[:5])

print("\nrandom 12:")
for q in plan[100:112]:
    print("  %2d->%2d  %s" % (q["old_len"], q["new_len"], q["new"]))
