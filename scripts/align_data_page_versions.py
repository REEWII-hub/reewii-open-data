# -*- coding: utf-8 -*-
"""把 25 个数据表页里「Catalogue v2.3.0 · data v2.4.0」的双版本表述统一成 v2.4.0。

plan: 只打印将要替换的片段；apply: 真正写入。
用法: python scripts/align_data_page_versions.py plan|apply
"""
import re
import sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa: E402

MODE = (sys.argv[1] if len(sys.argv) > 1 else "plan").lower()
HANDLES = [
    "bar-stool-height", "bathroom-vanity-clearance", "bedroom-circulation", "bookshelf-depth-sizes",
    "closet-aisle", "closet-depth-sizes", "coffee-table-sizes", "crib-clearance", "curtain-rod-length",
    "desk-chair-clearance", "dining-chair-pullout", "dining-table-sizes", "doorway-stair-clearance",
    "dresser-clearance", "furniture-clearance-dimensions", "kitchen-island-aisle-width",
    "laundry-clearance", "lighting-placement", "mattress-sizes", "nightstand-height", "rug-sizes",
    "sideboard-depth", "sofa-sizes", "tv-size-viewing-distance", "wall-art-hanging-height",
]

REGEX_PAIRS = [
    (r"\(catalogue release v2\.3\.0; table first published (\d{4}-\d{2}-\d{2})\)",
     r"(table first published \1)"),
]
PAIRS = [
    ("<span>Catalogue <b>v2.3.0</b> · data <b>v2.4.0</b></span>",
     "<span><b>v2.4.0</b> · 25 datasets</span>"),
    ("<b>Catalogue release v2.3.0 — data v2.4.0, 25 datasets, 287 rows, CC BY 4.0.</b>",
     "<b>Release v2.4.0, 25 datasets, 287 rows, CC BY 4.0.</b>"),
    ("(catalogue release v2.3.0; table first published 2026-12-15)",
     "(table first published 2026-12-15)"),
    ("note   = {v2.4.0 [Data set], catalogue release v2.3.0, CC BY 4.0},",
     "note   = {v2.4.0 [Data set], CC BY 4.0},"),
    ("table v1.0.0, inside catalogue release v2.3.0 (data v2.4.0)",
     "table v1.0.0, inside release v2.4.0"),
]

# handle -> id
ids = {}
cursor = None
while True:
    q = '''query($c: String){ pages(first:100, after:$c){ pageInfo{ hasNextPage endCursor }
      edges{ node{ id handle } } } }'''
    d = gql(q, {"c": cursor})["pages"]
    for e in d["edges"]:
        ids[e["node"]["handle"]] = e["node"]["id"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cursor = d["pageInfo"]["endCursor"]
print("pages indexed:", len(ids))

Q = 'query($id: ID!){ page(id:$id){ handle body } }'
MUT = '''mutation u($id: ID!, $page: PageUpdateInput!) { pageUpdate(id: $id, page: $page) {
  page { handle } userErrors { field message } } }'''

todo = 0
for h in HANDLES:
    pid = ids.get(h)
    if not pid:
        print("%-34s MISSING PAGE" % h)
        continue
    body = gql(Q, {"id": pid})["page"]["body"]
    new = body
    hits = 0
    for old, rep in PAIRS:
        hits += new.count(old)
        new = new.replace(old, rep)
    for pat, rep in REGEX_PAIRS:
        new, k = re.subn(pat, rep, new)
        hits += k
    left = new.count("v2.3.0")
    if not hits:
        print("%-34s no pattern (v2.3.0 x%d)" % (h, left))
        continue
    todo += 1
    if MODE == "plan":
        print("%-34s x%-2d -> after v2.3.0 x%d" % (h, hits, left))
    else:
        r = gql(MUT, {"id": pid, "page": {"body": new}})["pageUpdate"]
        print("%-34s x%-2d written userErrors=%s" % (h, hits, r["userErrors"]))
print("pages needing change:", todo)
