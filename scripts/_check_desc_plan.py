# -*- utf-8 -*-
import collections, io, json
plan = json.load(io.open("dist/product_seo_desc_plan.json", encoding="utf-8"))
c = collections.Counter(p["new"] for p in plan)
dups = [k for k, v in c.items() if v > 1]
print("plan", len(plan), "| distinct", len(c), "| dup groups", len(dups), "| rows in them", sum(c[k] for k in dups))
if dups:
    k = dups[0]
    print("sample group:", k[:90])
    for p in [x for x in plan if x["new"] == k][:4]:
        print("   ", p["handle"][:44])
lens = [len(p["new"]) for p in plan]
print("len min/max/avg", min(lens), max(lens), round(sum(lens) / len(lens), 1))
