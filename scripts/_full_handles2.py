# -*- utf-8 -*-
import io, json, sys
plan = json.load(io.open("dist/product_seo_title_plan.json", encoding="utf-8"))
seen = 0
for p in plan:
    if p["kind"] == "dup+attr":
        print(p["handle"], "|", p["new"])
        seen += 1
        if seen >= 3:
            break
