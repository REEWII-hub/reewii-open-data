# -*- utf-8 -*-
"""Check live HTML for liquid errors and confirm which theme is published."""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

t = io.open("dist/lr2.html", encoding="utf-8").read()
for kw in ["Liquid error", "rw-chero", "hero_heading", "ProductGridContainer"]:
    print("%-20s %d" % (kw, t.count(kw)))
i = t.find("Liquid error")
if i > 0:
    print(repr(t[i:i + 200]))

Q = """query { themes(first: 10) { nodes { id name role } } }"""
print(gql(Q))
