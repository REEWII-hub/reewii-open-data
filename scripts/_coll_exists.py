# -*- coding: utf-8 -*-
"""Quick collection existence check by handle."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($q: String!) { collections(first: 5, query: $q) { nodes { handle title } } }"""
for h in sys.argv[1:]:
    n = gql(Q, {"q": "handle:%s" % h})["collections"]["nodes"]
    print(h, "->", [x["handle"] for x in n] or "MISSING")
