# -*- coding: utf-8 -*-
"""open-data 页：把残留的 24 口径改成 25，并补两枚计算器入口。幂等，--apply 才写。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($q: String!) { pages(first: 1, query: $q) { nodes { id body } } }"""
M = """mutation($id: ID!, $page: PageUpdateInput!) { pageUpdate(id: $id, page: $page) { page { id } userErrors { field message } } }"""

REPL = [
    ("the 24 CSVs come down as package data", "the 25 CSVs come down as package data"),
    ("24 sizing tables as one long-form post", "all 25 sizing tables as one long-form post"),
]
TOOLS = """
  <p>Tools built on these tables: the <a href="/pages/sofa-size-calculator">sofa size calculator</a> returns the widest sofa a wall takes, the balanced width range and the seat depth band; the <a href="/pages/doorway-fit-calculator">doorway fit calculator</a> returns a pass or fail for a given piece and door, the narrowest door that clears it, and the clear circle a 90-degree stair turn needs.</p>
"""

node = gql(Q, {"q": "handle:open-data"})["pages"]["nodes"][0]
pid, b0 = node["id"], node["body"] or ""
b = b0
for old, new in REPL:
    if old in b:
        b = b.replace(old, new); print("fixed:", old)
    elif new in b:
        print("already fixed:", new)
    else:
        print("NOT FOUND:", old)
if "/pages/doorway-fit-calculator" not in b:
    if b.rstrip().endswith("</div>"):
        b = b.rstrip()[: -len("</div>")] + TOOLS + "</div>\n"
    else:
        b = b.rstrip() + TOOLS
    print("tools block appended")
else:
    print("tools block already present")
print("chars %d -> %d" % (len(b0), len(b)))
if b != b0 and "--apply" in sys.argv:
    r = gql(M, {"id": pid, "page": {"body": b}})["pageUpdate"]
    print("userErrors:", r["userErrors"])
