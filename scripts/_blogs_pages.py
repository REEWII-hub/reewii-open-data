# -*- utf-8 -*-
"""Check blog handles, page handles, and article count per blog."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query { blogs(first: 10) { nodes { id handle title articles(first: 1) { nodes { handle publishedAt } } } } }"""
d = gql(Q)
print(d)
Q2 = """query { pages(first: 20, query: "handle:sofa-size-calculator OR handle:doorway-fit-calculator OR handle:rug-size-calculator OR handle:open-data OR handle:sofa-sizes") { nodes { handle title updatedAt } } }"""
print(gql(Q2))
