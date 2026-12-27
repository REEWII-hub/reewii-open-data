# -*- utf-8 -*-
"""Measure overlap between the 12 collections whose title carries a stray ' (2)' and their siblings."""
import io, json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

QC = """query($q:String!){ collections(first:1, query:$q) { nodes{ id handle title productsCount{count}
  products(first:250){ pageInfo{hasNextPage endCursor} nodes{ id handle } } } } }"""
QP = """query($id:ID!, $after:String){ collection(id:$id){ products(first:250, after:$after){
  pageInfo{hasNextPage endCursor} nodes{ id handle } } } }"""


def ids_of(handle):
    c = gql(QC, {"q": "handle:" + handle})["collections"]["nodes"]
    if not c:
        return None, None, []
    c = c[0]
    pp = c["products"]; cur = [n["id"] for n in pp["nodes"]]; after = pp["pageInfo"]["endCursor"]
    while pp["pageInfo"]["hasNextPage"]:
        pp = gql(QP, {"id": c["id"], "after": after})["collection"]["products"]
        cur += [n["id"] for n in pp["nodes"]]; after = pp["pageInfo"]["endCursor"]
    return c["id"], c["handle"], cur


rows = json.loads(io.open("dist/colls_all.json", encoding="utf-8").read())
p2 = [c for c in rows if re.search(r"\(2\)\s*$", c["title"].strip())]
res = []
for c in p2:
    base = re.sub(r"\s*\(2\)\s*$", "", c["title"].strip())
    sib = [x for x in rows if x["id"] != c["id"] and x["title"].strip().lower() == base.lower()]
    a_id, a_h, a = ids_of(c["handle"])
    sib_h = sib[0]["handle"] if sib else None
    b = []
    if sib_h:
        _, _, b = ids_of(sib_h)
    ov = len(set(a) & set(b)) if b else 0
    r = {"handle": c["handle"], "title": c["title"], "sibling": sib_h, "n_a": len(a), "n_b": len(b),
         "overlap": ov, "a_only": sorted(set(a) - set(b)) if b else a, "b_only_n": len(set(b) - set(a)) if b else 0}
    res.append(r)
    print("%-32s n=%3d sib=%-44s n=%3d overlap=%3d a_only=%3d b_only=%3d" %
          (r["handle"][:32], r["n_a"], (sib_h or "-")[:44], r["n_b"], ov, len(r["a_only"]), r["b_only_n"]))
io.open("dist/dup2_overlap.json", "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=1))
