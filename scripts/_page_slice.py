# -*- coding: utf-8 -*-
"""Print head/tail slices of a page body to find a safe injection point."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($q: String!) { pages(first: 1, query: $q) { nodes { id handle body } } }"""
handle = sys.argv[1]
part = sys.argv[2] if len(sys.argv) > 2 else "tail"
n = int(sys.argv[3]) if len(sys.argv) > 3 else 900
b = gql(Q, {"q": "handle:%s" % handle})["pages"]["nodes"][0]["body"]
print("chars", len(b))
print(b[:n] if part == "head" else b[-n:])
