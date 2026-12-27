# -*- utf-8 -*-
"""Check which bedroom/dataset pages exist."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query { pages(first: 50, query: "bedroom OR nightstand OR rug OR mattress") { nodes { handle title } } }"""
for n in gql(Q)["pages"]["nodes"]:
    print(n["handle"], "|", n["title"])
