# -*- coding: utf-8 -*-
"""Insert an internal-link sentence into existing pages (idempotent).

  python scripts\add_internal_links.py --apply
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q_GET = """query($q: String!) { pages(first: 1, query: $q) { nodes { id handle body } } }"""
M_UP = """mutation($id: ID!, $page: PageUpdateInput!) { pageUpdate(id: $id, page: $page) { page { id } userErrors { field message } } }"""

# (handle, anchor to insert BEFORE, html)  -> use anchor=None to append at end
EDITS = [
    ("doorway-stair-clearance", "<p>How to quote these figures:",
     '<p>Run your own numbers instead of reading down a table: the <a href="/pages/doorway-fit-calculator">doorway fit calculator</a> returns a pass or fail for your piece, the narrowest door that still clears it, and the clear circle a 90-degree stair turn needs.</p>'),
    ("sofa-through-door", None,
     '<p>Check a specific piece against a specific door: the <a href="/pages/doorway-fit-calculator">doorway fit calculator</a> takes your sofa dimensions and the clear opening and returns pass or fail plus the landing depth for the stair turn.</p>'),
    ("sofa-sizes", None,
     '<p>Turn these rows into your own numbers: <a href="/pages/sofa-size-calculator">sofa size calculator</a> for the widest piece your wall takes, and the <a href="/pages/doorway-fit-calculator">doorway fit calculator</a> for whether it arrives in the room at all.</p>'),
    ("sofa-size-calculator", None,
     '<p>Before you buy: does the frame clear the door and the stair turn? <a href="/pages/doorway-fit-calculator">Doorway fit calculator</a>.</p>'),
]


def main(apply_):
    for handle, anchor, html in EDITS:
        d = gql(Q_GET, {"q": "handle:%s" % handle})["pages"]["nodes"]
        if not d:
            print("MISSING page:", handle); continue
        body = d[0]["body"] or ""
        if "/pages/doorway-fit-calculator" in body or "/pages/sofa-size-calculator" in body:
            print("skip (already linked):", handle); continue
        new = body.replace(anchor, html + anchor) if anchor else body + html
        if new == body:
            print("ANCHOR NOT FOUND:", handle); continue
        print("%-24s %d -> %d chars" % (handle, len(body), len(new)))
        if apply_:
            r = gql(M_UP, {"id": d[0]["id"], "page": {"body": new}})["pageUpdate"]
            print("   userErrors:", r["userErrors"])


if __name__ == "__main__":
    main("--apply" in sys.argv)
