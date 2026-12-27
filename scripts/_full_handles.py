# -*- utf-8 -*-
import io, json
plan = json.load(io.open("dist/product_seo_title_plan.json", encoding="utf-8"))
ms = [p for p in plan if p["kind"] == "missing"][:5]
for p in ms:
    print(p["handle"])
