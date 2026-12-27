# -*- coding: utf-8 -*-
"""Show every context of a literal inside a page body, to fix stale numbers safely."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($q: String!) { pages(first: 1, query: $q) { nodes { id body } } }"""
handle, needle = sys.argv[1], sys.argv[2]
b = gql(Q, {"q": "handle:%s" % handle})["pages"]["nodes"][0]["body"] or ""
hits = [m.start() for m in re.finditer(re.escape(needle), b)]
print("total %d hits of %r" % (len(hits), needle))
for h in hits:
    print("---", b[max(0, h - 90):h + 90].replace("\n", " "))
