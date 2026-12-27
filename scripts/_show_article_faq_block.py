# -*- utf-8 -*-
import json, os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

h = sys.argv[1] if len(sys.argv) > 1 else "sofa-coffee-table-distance"
Q = """query($q: String!) { articles(first: 2, query: $q) { nodes { handle body } } }"""
d = gql(Q, {"q": "handle:" + h})["articles"]["nodes"][0]
b = d["body"]
i = b.lower().find("frequently asked")
print("len", len(b), "faqidx", i)
print(b[max(0, i - 400): i + 2200])
