# -*- coding: utf-8 -*-
"""打印模拟替换后仍残留的 2.3.0 上下文（独立实现，不 import 会执行主流程的脚本）。"""
import re
import sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa: E402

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

ids, cursor = {}, None
while True:
    q = '''query($c: String){ pages(first:100, after:$c){ pageInfo{ hasNextPage endCursor }
      edges{ node{ id handle } } } }'''
    d = gql(q, {"c": cursor})["pages"]
    for e in d["edges"]:
        ids[e["node"]["handle"]] = e["node"]["id"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cursor = d["pageInfo"]["endCursor"]

for h in ("bar-stool-height", "crib-clearance"):
    body = gql('query($id: ID!){ page(id:$id){ body } }', {"id": ids[h]})["page"]["body"]
    for old, rep in PAIRS:
        body = body.replace(old, rep)
    print("==", h)
    for m in re.finditer(r"2\.3\.0", body):
        print("   ", repr(body[max(0, m.start() - 210):m.start() + 130]))
