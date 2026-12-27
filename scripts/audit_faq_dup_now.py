# -*- utf-8 -*-
"""Recount collections whose custom.faq_json is byte-identical to at least one other collection."""
import hashlib, json, io, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { handle title metafield(namespace: "custom", key: "faq_json") { value } productsCount { count } } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

g = collections.defaultdict(list)
for r in rows:
    v = (r.get("metafield") or {}).get("value")
    if not v:
        continue
    h = hashlib.md5(v.encode()).hexdigest()
    g[h].append(r)
dups = [(h, v) for h, v in g.items() if len(v) > 1]
print("collections total", len(rows), "| with faq", sum(len(v) for v in g.values()), "| dup groups", len(dups),
      "| collections inside dup groups", sum(len(v) for _, v in dups))
out = []
for h, v in sorted(dups, key=lambda kv: -len(kv[1])):
    out.append({"size": len(v), "handles": [{"handle": r["handle"], "n": r["productsCount"]["count"]} for r in v]})
json.dump(out, io.open("dist/coll_faq_dup_now.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for o in out[:8]:
    print(o["size"], [x["handle"] + "(" + str(x["n"]) + ")" for x in o["handles"]][:8])
