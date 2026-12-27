# -*- utf-8 -*-
"""Show which article titles the current rules match, per rule, for a precision check."""
import io, json, re

plan = json.load(io.open("dist/article_sizing_plan.json", encoding="utf-8"))
by = {}
for p in plan:
    by.setdefault(p["rule"], []).append(p["title"])
for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
    print("\n### %s  (%d)" % (k, len(v)))
    for t in v[:6]:
        print("   -", t[:90])
