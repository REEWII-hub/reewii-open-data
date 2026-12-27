# -*- coding: utf-8 -*-
"""Show the exact sentence around every '24 ...' citation so replacements are precise."""
import io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query($after: String) {
  pages(first: 250, after: $after) { nodes { handle body } pageInfo { hasNextPage endCursor } }
}"""
pages, cur = [], None
while True:
    d = gql(Q, {"after": cur})["pages"]
    pages += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

pat = re.compile(r"24 (US furniture|datasets|sizing|tables)", re.I)
for p in pages:
    body = p["body"] or ""
    for m in pat.finditer(body):
        print("%-38s | %s" % (p["handle"], body[max(0, m.start() - 60):m.start() + 110].replace("\n", " ")))
