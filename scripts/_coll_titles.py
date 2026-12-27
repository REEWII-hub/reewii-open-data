# -*- utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query { collections(first: 20, query: "handle:outdoor OR handle:bedroom-furniture OR handle:kitchen OR handle:living-room") { nodes { handle title templateSuffix } } }"""
for c in gql(Q)["collections"]["nodes"]:
    print(c["handle"], "|", c["title"], "|", c["templateSuffix"])
