# -*- utf-8 -*-
import io, json, collections
d = json.load(io.open("dist/coll_product_counts.json", encoding="utf-8"))
print(type(d), len(d))
rows = d if isinstance(d, list) else d.get("collections", d)
if isinstance(rows, dict):
    rows = list(rows.values())
zero = [r for r in rows if (r.get("count") or r.get("productsCount")) == 0]
small = [r for r in rows if 0 < (r.get("count") or 0) < 4]
print("collections", len(rows), "| empty", len(zero), "| <4 products", len(small))
for r in zero[:10]:
    print("  ", r.get("handle"))
