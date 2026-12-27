# -*- utf-8 -*-
"""Rank collections whose FAQ is still shared boilerplate, weighted by product count.

Output: dist/coll_faq_next_targets.json — top candidates for the next rewrite batches.
"""
import hashlib, io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { handle title productsCount { count }
          faq: metafield(namespace: "custom", key: "faq_json") { value }
          ab: metafield(namespace: "custom", key: "answer_block") { value } } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

sig_count = {}
for c in rows:
    v = ((c.get("faq") or {}).get("value") or "")
    sig_count[hashlib.md5(v.encode()).hexdigest()] = sig_count.get(hashlib.md5(v.encode()).hexdigest(), 0) + 1

out = []
for c in rows:
    v = ((c.get("faq") or {}).get("value") or "")
    s = hashlib.md5(v.encode()).hexdigest()
    out.append({"handle": c["handle"], "title": c["title"], "n": c["productsCount"]["count"],
                "sig": s[:8], "shared": sig_count[s], "ab": ((c.get("ab") or {}).get("value") or "")[:220]})

shared = [o for o in out if o["shared"] >= 4]
shared.sort(key=lambda o: -o["n"])
print("collections on a shared FAQ template:", len(shared), "of", len(out))
io.open("dist/coll_faq_next_targets.json", "w", encoding="utf-8").write(json.dumps(shared, ensure_ascii=False, indent=1))
for o in shared[:24]:
    print("%5d  share %3d  %-34s %s" % (o["n"], o["shared"], o["handle"][:34], o["title"][:34]))
