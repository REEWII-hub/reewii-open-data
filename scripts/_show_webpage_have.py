# -*- utf-8 -*-
import io, json
rows = json.load(io.open("dist/pages_schema_matrix.json", encoding="utf-8"))
has = [r["url"].replace("https://reewii.com", "") for r in rows if r.get("WebPage")]
print("有 WebPage:", len(has))
print("\n".join(has))
print("\n各类 type 分布:")
from collections import Counter
c = Counter()
for r in rows:
    for t in r.get("types", []):
        c[t] += 1
for k, v in c.most_common():
    print("  %-22s %d" % (k, v))
