# -*- utf-8 -*-
import io, json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after:String){ collections(first:250, after:$after) { pageInfo{hasNextPage endCursor}
  nodes{ id handle title productsCount{count} } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
io.open("dist/colls_all.json", "w", encoding="utf-8").write(json.dumps(rows, ensure_ascii=False))
print("collections", len(rows))
p2 = [c for c in rows if re.search(r"\(2\)\s*$", c["title"].strip())]
print("with (2) suffix", len(p2))
for c in p2:
    base = re.sub(r"\s*\(2\)\s*$", "", c["title"].strip())
    sib = [x for x in rows if x["id"] != c["id"] and x["title"].strip().lower() == base.lower()]
    print("%-40s %-6s n=%s | sibling: %s" % (c["handle"][:40], "", c["productsCount"]["count"],
          ("%s n=%s" % (sib[0]["handle"], sib[0]["productsCount"]["count"])) if sib else "NONE"))
