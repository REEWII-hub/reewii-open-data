# -*- coding: utf-8 -*-
"""Fix the stale citation count on dataset pages: '24 US furniture sizing and clearance datasets' -> '25 ...'.

Usage: python scripts/fix_dataset_citation_24to25.py [--apply]
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

OLD = "ReeWii Open Data: 24 US furniture sizing and clearance datasets"
NEW = "ReeWii Open Data: 25 US furniture sizing and clearance datasets"

Q = """
query($after: String) {
  pages(first: 250, after: $after) {
    nodes { id handle body templateSuffix }
    pageInfo { hasNextPage endCursor }
  }
}"""

M = """
mutation($id: ID!, $body: String!) {
  pageUpdate(id: $id, page: {body: $body}) { page { id handle } userErrors { field message } }
}"""

pages, cur = [], None
while True:
    d = gql(Q, {"after": cur})["pages"]
    pages += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

targets = [p for p in pages if OLD in (p["body"] or "") and p["handle"] != "open-data-changelog"]
print("targets:", len(targets))
apply = "--apply" in sys.argv
for p in targets:
    new_body = p["body"].replace(OLD, NEW)
    left = new_body.count("24 US furniture")
    if not apply:
        print("  would fix", p["handle"], "| remaining 24:", left)
        continue
    d = gql(M, {"id": p["id"], "body": new_body})["pageUpdate"]
    print("  fixed %-38s errs=%s" % (p["handle"], d["userErrors"]))
print("done. apply=%s" % apply)
