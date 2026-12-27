# -*- utf-8 -*-
"""Count products per collection for all collections and bucket them."""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { handle title productsCount { count } } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

data = [{"handle": c["handle"], "title": c["title"], "n": c["productsCount"]["count"]} for c in rows]
io.open("dist/coll_product_counts.json", "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=1))
zero = [d for d in data if d["n"] == 0]
tiny = [d for d in data if 1 <= d["n"] <= 3]
print("collections", len(data), "| zero-product", len(zero), "| 1-3 products", len(tiny))
print("total products across collections", sum(d["n"] for d in data))
print("--- zero-product samples")
for d in zero[:15]:
    print("   %-40s %s" % (d["handle"][:40], d["title"][:40]))
print("--- largest")
for d in sorted(data, key=lambda x: -x["n"])[:8]:
    print("   %-40s %6d" % (d["handle"][:40], d["n"]))
