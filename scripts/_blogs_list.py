# -*- utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query { blogs(first: 5) { nodes { handle title articles(first: 3) { nodes { handle } } } } }"""
d = gql(Q, {})
for b in d["blogs"]["nodes"]:
    print(b["handle"], "|", b["title"], "|", [a["handle"] for a in b["articles"]["nodes"]])
