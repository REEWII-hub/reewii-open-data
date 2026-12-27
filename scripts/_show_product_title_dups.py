# -*- utf-8 -*-
import json, io
d = json.load(io.open("dist/product_title_dups.json", encoding="utf-8"))
print("dup groups", len(d), "| products", sum(x["n"] for x in d))
for x in sorted(d, key=lambda y: -y["n"])[:10]:
    print("%dx %r" % (x["n"], x["title"][:70]))
    print("    ", x["handles"][:5])
