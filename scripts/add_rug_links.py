# -*- coding: utf-8 -*-
"""Add rug-calculator internal links to the rug dataset, the rug verdict page and open-data."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($q: String!) { pages(first: 1, query: $q) { nodes { id handle body } } }"""
M = """mutation($id: ID!, $page: PageUpdateInput!) { pageUpdate(id: $id, page: $page) { page { id } userErrors { field message } } }"""

EDITS = [
    ("rug-sizes", None,
     '<p>Turn the row you just read into your own room: the <a href="/pages/rug-size-calculator">rug size calculator</a> takes the sofa, table, bed or hallway and returns the minimum rug rectangle, the nearest standard size and whether it has to be laid rotated.</p>'),
    ("rug-size-for-living-room", None,
     '<p>Check your own numbers: <a href="/pages/rug-size-calculator">rug size calculator</a> for the minimum rectangle and the standard size that covers it.</p>'),
    ("open-data", "<p>Tools built on these tables:",
     '<p>Tools built on these tables: the <a href="/pages/sofa-size-calculator">sofa size calculator</a>, the <a href="/pages/doorway-fit-calculator">doorway fit calculator</a> and the <a href="/pages/rug-size-calculator">rug size calculator</a> each take your room and return the number (and the rule it applied).</p>\n<!--rw-tools-->'),
]

for handle, anchor, html in EDITS:
    nodes = gql(Q, {"q": "handle:%s" % handle})["pages"]["nodes"]
    if not nodes:
        print("MISSING:", handle); continue
    pid, body = nodes[0]["id"], nodes[0]["body"] or ""
    if "/pages/rug-size-calculator" in body:
        print("skip (linked):", handle); continue
    if handle == "open-data":
        old = '<p>Tools built on these tables: the <a href="/pages/sofa-size-calculator">sofa size calculator</a>'
        if old in body:
            # replace the whole existing tools paragraph line
            import re
            body2 = re.sub(r"<p>Tools built on these tables:[\s\S]*?</p>\n?<!--rw-tools-->", html, body)
            if body2 == body:
                body2 = re.sub(r"<p>Tools built on these tables:[\s\S]*?</p>", html, body)
            print("%-22s %d -> %d chars" % (handle, len(body), len(body2)))
            if "--apply" in sys.argv:
                print("   userErrors:", gql(M, {"id": pid, "page": {"body": body2}})["pageUpdate"]["userErrors"])
            continue
    new = (body + html) if anchor is None else body.replace(anchor, html + anchor)
    print("%-22s %d -> %d chars" % (handle, len(body), len(new)))
    if "--apply" in sys.argv:
        print("   userErrors:", gql(M, {"id": pid, "page": {"body": new}})["pageUpdate"]["userErrors"])
