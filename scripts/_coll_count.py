# -*- utf-8 -*-
"""Does the Admin API expose a product count per collection?"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

for q in ["""query { collections(first: 3) { nodes { handle productsCount } } }""",
          """query { collection(id: "gid://shopify/Collection/1") { productsCount } }"""]:
    try:
        print(gql(q))
    except Exception as e:
        print("ERR", str(e)[:160])
