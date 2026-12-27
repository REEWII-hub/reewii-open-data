# -*- utf-8 -*-
"""Find collections whose seo description is too short to be useful (or empty) and propose a longer one."""
import argparse, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle title productsCount { count } seo { title description }
    ab: metafield(namespace: "custom", key: "answer_block") { value } } } }"""
UPD = """mutation($input: CollectionInput!) { collectionUpdate(collection: $input) {
  collection { handle } userErrors { field message } } }"""

ap = "--apply" in sys.argv
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
short = [r for r in rows if len(((r.get("seo") or {}).get("description") or "").strip()) < 70]
print("collections", len(rows), "| desc shorter than 70 chars", len(short))
for r in sorted(short, key=lambda x: -x["productsCount"]["count"])[:12]:
    print("%-32s n=%-5d len=%-3d %r" % (r["handle"], r["productsCount"]["count"],
                                        len((r["seo"]["description"] or "")), (r["seo"]["description"] or "")[:60]))
json.dump([{"handle": r["handle"], "n": r["productsCount"]["count"], "d": r["seo"]["description"]} for r in short],
          io.open("dist/coll_desc_short.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
