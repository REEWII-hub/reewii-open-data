# -*- utf-8 -*-
import io, json
p = json.load(io.open("dist/product_seo_title_plan.json", encoding="utf-8"))
print(len(p))
ms = [x for x in p if x["kind"] == "missing"][:6]
for x in ms:
    print("  handle:", x["handle"][:50])
    print("   new:", x["new"])
dup = [x for x in p if x["kind"] == "dup+attr"][:4]
for x in dup:
    print("  old:", x["old"][:70], "\n   new:", x["new"])
