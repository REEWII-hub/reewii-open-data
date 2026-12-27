# -*- coding: utf-8 -*-
"""打印指定 handle 页 body 里每一处 2.3.0 的上下文。"""
import re
import sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa: E402

HANDLE = sys.argv[1] if len(sys.argv) > 1 else "mattress-sizes"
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

pid = ids.get(HANDLE)
print("id:", pid)
body = gql('query($id: ID!){ page(id:$id){ body } }', {"id": pid})["page"]["body"]
print("len", len(body))
for m in re.finditer(r"2\.3\.0", body):
    print("-" * 60)
    print(repr(body[max(0, m.start() - 280):m.start() + 220]))
